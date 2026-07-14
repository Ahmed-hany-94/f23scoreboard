from flask import Flask, render_template, request, jsonify, send_file
import os
import json
from file_io import FifaBigFile
from core import EditAction, Compression
import config

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# تحميل بيانات الـ offsets
OFFSETS_DATA = config.load_offsets_data() or {}
CURRENT_FILE = None
CURRENT_FILE_PATH = None

@app.route('/')
def index():
    # صفحة الواجهة الرئيسية
    return render_template('index.html')

@app.route('/api/load-offsets', methods=['GET'])
def get_offsets():
    return jsonify(OFFSETS_DATA)

@app.route('/api/upload', methods=['POST'])
def upload_file():
    global CURRENT_FILE, CURRENT_FILE_PATH
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)
    CURRENT_FILE_PATH = filepath
    
    try:
        # قراءة ملف الـ .BIG باستخدام الكلاس الخاص بك
        CURRENT_FILE = FifaBigFile(filepath)
        CURRENT_FILE.read_archive()
        
        # التعرف على الاسم الداخلي لتحديد الـ offsets المناسبة
        from utils import read_internal_name
        internal_name = read_internal_name(filepath) or "2002" # افتراضي
        
        # تجميع القيم الحالية من الـ offsets المخزنة
        detected_offsets = OFFSETS_DATA.get(internal_name, {})
        
        return jsonify({
            "status": "success",
            "filename": file.filename,
            "internal_name": internal_name,
            "data": detected_offsets
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/save', methods=['POST'])
def save_changes():
    global CURRENT_FILE_PATH
    if not CURRENT_FILE_PATH:
        return jsonify({"error": "No file loaded"}), 400
    
    req_data = request.json
    # هنا يمكنك دمج منطق التعديل والحفظ الفعلي وكتابة الـ bytes الجديدة
    # بناءً على الكود الخاص بك في `gui.py` (دالة الحفظ والتعديل)
    
    return jsonify({"status": "success", "message": "Changes saved successfully!"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)