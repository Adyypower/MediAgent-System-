import os
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from langchain_core.messages import HumanMessage
from agent import medical_agent 
from rag import process_pdf 
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, login_user, LoginManager, login_required, logout_user, current_user

app = Flask(__name__)
app.config['SECRET_KEY'] = 'hackathon-secret-key-123' # Change this for production
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# --- 1. DATABASE MODELS ---
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    medical_profile = db.Column(db.Text, default="") # Stores allergies, conditions, etc.
    chats = db.relationship('Chat', backref='user', lazy=True)

class Chat(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), default="New Chat")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    messages = db.relationship('Message', backref='chat', lazy=True, cascade="all, delete-orphan")

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    chat_id = db.Column(db.Integer, db.ForeignKey('chat.id'), nullable=False)
    sender = db.Column(db.String(10), nullable=False) # 'user' or 'ai'
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    attachment_type = db.Column(db.String(20), nullable=True) # 'image' or 'pdf'
    attachment_path = db.Column(db.Text, nullable=True)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Create Database Tables
with app.app_context():
    db.create_all()

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# --- TTS ENDPOINT (Server-Side Voice) ---
from gtts import gTTS
import re
import uuid # Added for unique filenames

def clean_text_for_speech(text):
    # Remove Emojis and Special Characters
    # Unicode ranges for emojis and symbols
    clean = re.sub(r'[^\w\s,.?!]', '', text) 
    # Remove Markdown
    clean = clean.replace('*', '').replace('#', '').replace('`', '')
    # Remove Confidence Tag
    clean = re.sub(r'\|\|CONFIDENCE:\d+\|\|', '', clean)
    return clean.strip()

@app.route('/speak', methods=['POST'])
def speak():
    data = request.json
    text = data.get('text', '')
    lang = data.get('lang', 'en')

    # Map frontend lang codes to gTTS lang codes
    # gTTS supports 'hi' for Hindi, 'ta' for Tamil, 'en' for English
    gtts_lang = 'en'
    if 'hi' in lang: gtts_lang = 'hi'
    elif 'ta' in lang: gtts_lang = 'ta'
    
    clean_text = clean_text_for_speech(text)
    
    if not clean_text:
        return jsonify({"error": "No text to speak"}), 400

    try:
        tts = gTTS(text=clean_text, lang=gtts_lang, slow=False)
        filename = f"speech_{uuid.uuid4().hex[:8]}.mp3"
        filepath = os.path.join("uploads", filename)
        tts.save(filepath)
        
        return jsonify({"audio_url": f"/uploads/{filename}"})
    except Exception as e:
        print(f"TTS Error: {e}")
        return jsonify({"error": str(e)}), 500

# --- 2. AUTH ROUTES ---

@app.route('/')
def landing():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard', **request.args))
    return render_template('landing.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and user.password == password:
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return redirect(url_for('register'))
        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return redirect(url_for('dashboard'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('landing'))

@app.route('/dashboard')
@login_required
def dashboard():
    chat_id = request.args.get('chat_id')
    return render_template('index.html', username=current_user.username, chat_id=chat_id)

# --- 3. CHAT HISTORY API ---

@app.route('/api/chats', methods=['GET'])
@login_required
def get_chats():
    # Get user's chats, newest first
    chats = Chat.query.filter_by(user_id=current_user.id).order_by(Chat.created_at.desc()).all()
    return jsonify([{'id': c.id, 'title': c.title} for c in chats])

@app.route('/api/chats/<int:chat_id>/messages', methods=['GET'])
@login_required
def get_messages(chat_id):
    chat = Chat.query.get_or_404(chat_id)
    if chat.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    return jsonify([{
        'sender': m.sender, 
        'content': m.content,
        'attachment_type': m.attachment_type,
        'attachment_path': m.attachment_path
    } for m in chat.messages])

# --- 4. AI & UPLOAD ROUTES ---

@app.route('/upload', methods=['POST'])
@login_required
def upload_file():
    if 'file' not in request.files: return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '': return jsonify({"error": "No selected file"}), 400
    
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)
    
    # Check file extension
    ext = file.filename.lower().split('.')[-1]
    
    if ext == 'pdf':
        try:
            status = process_pdf(filepath)
            return jsonify({"message": status, "type": "pdf", "filename": file.filename, "web_path": f"/uploads/{file.filename}"})
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    elif ext in ['jpg', 'jpeg', 'png', 'webp']:
        return jsonify({"message": "Image uploaded successfully", "type": "image", "filepath": filepath, "filename": file.filename, "web_path": f"/uploads/{file.filename}"})
    else:
        return jsonify({"error": f"Unsupported file type: {ext}"}), 400

@app.route('/uploads/<path:filename>')
def serve_upload(filename):
    from flask import send_from_directory
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route('/download/<path:filename>')
@login_required
def download_file(filename):
    from flask import send_from_directory
    # We serve from uploads directory
    # filename might be 'reports/foo.md'
    directory = UPLOAD_FOLDER
    return send_from_directory(directory, filename, as_attachment=True)

@app.route('/download_chat/<int:chat_id>')
@login_required
def download_chat(chat_id):
    chat = Chat.query.get_or_404(chat_id)
    if chat.user_id != current_user.id:
        return "Unauthorized", 403
    
    # Generate content
    content = f"# Chat Export: {chat.title}\n"
    content += f"Date: {chat.created_at.strftime('%Y-%m-%d %H:%M')}\n\n"
    
    for msg in chat.messages:
        role = "MediAgent" if msg.sender == 'ai' else "You"
        content += f"**{role}**:\n{msg.content}\n\n---\n\n"
        
    # Create response
    from flask import Response
    return Response(
        content,
    mimetype="text/markdown",
        headers={"Content-disposition": f"attachment; filename=chat_{chat_id}.md"}
    )

@app.route('/chat', methods=['POST'])
@login_required
def chat():
    data = request.json
    user_input = data.get('message')
    chat_id = data.get('chat_id')
    
    # A. Validate or Create New Chat in DB
    # Handle optional image
    image_path = data.get('image_path')
    
    if not chat_id:
        new_chat = Chat(user_id=current_user.id, title=user_input[:30] + "...")
        db.session.add(new_chat)
        db.session.commit()
        chat_id = new_chat.id
    
    chat_obj = Chat.query.get(chat_id)
    
    # B. Save User Message
    attachment_type = None
    attachment_path_db = None
    
    if image_path:
        # FIX: Frontend sends '/uploads/filename', convert to local path
        if image_path.startswith('/uploads/'):
            image_path = image_path.lstrip('/') # Remove leading slash to make it relative 'uploads/filename'
        
        attachment_type = 'image'
        attachment_path_db = image_path
    elif data.get('pdf_path'):
        attachment_type = 'pdf'
        attachment_path_db = data.get('pdf_path')
        
    user_msg_db = Message(
        chat_id=chat_id, 
        sender='user', 
        content=user_input,
        attachment_type=attachment_type,
        attachment_path=attachment_path_db
    )
    db.session.add(user_msg_db)
    
    # Update title if it's the first message
    if chat_obj.title == "New Chat":
        chat_obj.title = user_input[:30] + "..."
    db.session.commit()

    # C. Run AI Agent
    config = {"configurable": {"thread_id": str(chat_id)}}
    
    # INJECT MEMORY: Add patient profile to the system prompt context
    context_prefix = ""
    # Check DB first (if we had it working fully) but for now let's read the file we created in the tool
    if os.path.exists("user_profile.txt"):
        with open("user_profile.txt", "r") as f:
            profile_data = f.read()
        if profile_data:
            context_prefix = f"PATIENT MEMORY (Previously mentioned):\n{profile_data}\n\n"
    
    # Also check the DB field if we used it (kept for migration)
    if current_user.medical_profile:
        context_prefix += f"PATIENT PROFILE (DB): {current_user.medical_profile}\n\n"
    
    full_input_text = context_prefix + user_input
    
    content_parts = [{"type": "text", "text": full_input_text}]
    
    if image_path and os.path.exists(image_path):
        import base64
        import mimetypes
        
        # Detect Mime Type
        mime_type, _ = mimetypes.guess_type(image_path)
        if not mime_type: mime_type = "image/jpeg"
        
        with open(image_path, "rb") as image_file:
            verify_image_data = base64.b64encode(image_file.read()).decode("utf-8")
            
        print(f"DEBUG: Sending image to AI. Path: {image_path}, Mime: {mime_type}, Size: {len(verify_image_data)}")
            
        content_parts.append({
            "type": "image_url",
            "image_url": {"url": f"data:{mime_type};base64,{verify_image_data}"}
        })

    input_message = HumanMessage(content=content_parts)
    print(f"DEBUG: Agent Input Message Content: {input_message.content}")
    output = medical_agent.invoke({"messages": [input_message]}, config=config)
    
    # D. Extract AI Response
    raw_content = output['messages'][-1].content
    final_response = ""
    if isinstance(raw_content, str): final_response = raw_content
    elif isinstance(raw_content, list):
        for block in raw_content:
            if isinstance(block, dict) and block.get('type') == 'text':
                final_response += block['text']
    else: final_response = str(raw_content)

    # E. Save AI Message
    ai_msg_db = Message(chat_id=chat_id, sender='ai', content=final_response)
    db.session.add(ai_msg_db)
    db.session.commit()

    return jsonify({"response": final_response, "chat_id": chat_id, "title": chat_obj.title})

@app.route('/chat_audio', methods=['POST'])
def chat_audio():
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400
        
    audio_file = request.files['audio']
    chat_id = request.form.get('chat_id')
    
    # Save temp file
    filename = f"temp_audio_{uuid.uuid4().hex}.webm"
    filepath = os.path.join("uploads", filename)
    audio_file.save(filepath)
    
    # Init Chat if needed
    if chat_id and chat_id != 'null' and chat_id != '':
        chat_obj = Chat.query.get(int(chat_id))
    else:
        chat_obj = Chat(user_id=current_user.id, title="Audio Chat")
        db.session.add(chat_obj)
        db.session.commit()

    # Read audio bytes
    with open(filepath, "rb") as f:
        audio_data = f.read()
    
    # Clean up temp file
    try:
        os.remove(filepath)
    except:
        pass

    # Invoke Agent with Audio Message
    from langchain_core.messages import HumanMessage
    
    # Note: We must ensure 'agent_machine' (or 'medical_agent') is available here.
    # Looking at 'chat()' above, it uses 'medical_agent'. 
    # Let's verify variable names. In previous steps it was 'agent_machine' in agent.py
    # but in app.py scan (Step 201), it uses 'medical_agent'.

    # LangChain Google GenAI supports parts with mime_type
    message = HumanMessage(
        content=[
            {
                "type": "text", 
                "text": "Please listen to this audio query. It may be in Hindi, Tamil, or English. Respond in the same language. Do not mention that you listened to audio, just answer normally."
            },
            {
                "type": "media", 
                "mime_type": "audio/webm", 
                "data": audio_data
            }
        ]
    )
    
    # config
    config = {"configurable": {"thread_id": str(chat_obj.id)}}
    
    result = medical_agent.invoke({"messages": [message]}, config=config)
    bot_response = result["messages"][-1].content
    
    # Handle response content parsing if it comes back as list/json
    final_response = ""
    if isinstance(bot_response, str): final_response = bot_response
    elif isinstance(bot_response, list):
        for block in bot_response:
             if isinstance(block, dict) and block.get('type') == 'text':
                 final_response += block['text']
             elif isinstance(block, str):
                 final_response += block
    else: final_response = str(bot_response)

    
    # Clean response for TTS (remove tags if any remain)
    clean_re = clean_text_for_speech(final_response)
    
    # Generate Audio Response
    lang_code = 'en'
    if re.search(r'[\u0900-\u097F]', final_response): # Hindi
        lang_code = 'hi'
    elif re.search(r'[\u0B80-\u0BFF]', final_response): # Tamil
        lang_code = 'ta'
        
    tts = gTTS(text=clean_re, lang=lang_code, slow=False)
    audio_resp_filename = f"response_{uuid.uuid4().hex[:8]}.mp3"
    audio_resp_path = os.path.join("uploads", audio_resp_filename)
    tts.save(audio_resp_path)

    # Save to DB
    user_msg = Message(chat_id=chat_obj.id, sender="user", content="[Audio Message]")
    db.session.add(user_msg)
    bot_msg = Message(chat_id=chat_obj.id, sender="bot", content=final_response)
    db.session.add(bot_msg)
    db.session.commit()

    return jsonify({
        'response': final_response, 
        'chat_id': chat_obj.id,
        'audio_url': f"/uploads/{audio_resp_filename}"
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)