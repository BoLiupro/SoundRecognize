from flask import Flask, request, send_from_directory,send_file
import os
from datetime import datetime
import speech_recognition as sr
from transformers import AutoModelForCausalLM, AutoTokenizer
from vosk import Model
import json
from gevent import pywsgi

app = Flask(__name__)

#### 初始化
# 语音转文字模型加载
r = sr.Recognizer() # 初始化语音识别器
vosk_model = Model("./model")  # Specify the path to your Vosk model
# # 对话模型和分词器加载
MODEL_DIR = "Yi-6B-Chat"  # 模型文件夹地址
Yi_model = AutoModelForCausalLM.from_pretrained(MODEL_DIR, torch_dtype="auto")  # 加载模型
tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR, use_fast=False)  # 加载分词器

UPLOAD_FOLDER = '/Users/liubo/Desktop/研究生/项目/声纹识别智能app/嵌入式/audioFiles'  
ESP32_IP = 'http://172.20.10.13'  # 替换为您的ESP32的IP地址
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def create_wav_header(data_size, sample_rate=16000, bits_per_sample=16, channels=1):
    header = bytes('RIFF', 'ascii')
    header += (data_size + 36).to_bytes(4, 'little')
    header += bytes('WAVE', 'ascii')
    header += bytes('fmt ', 'ascii')
    header += (16).to_bytes(4, 'little')
    header += (1).to_bytes(2, 'little')
    header += channels.to_bytes(2, 'little')
    header += sample_rate.to_bytes(4, 'little')
    byte_rate = sample_rate * channels * bits_per_sample // 8
    header += byte_rate.to_bytes(4, 'little')
    block_align = channels * bits_per_sample // 8
    header += block_align.to_bytes(2, 'little')
    header += bits_per_sample.to_bytes(2, 'little')
    header += bytes('data', 'ascii')
    header += data_size.to_bytes(4, 'little')
    return header

@app.route('/root', methods=['POST'])
def connectionTest():
    return "connected",200

@app.route('/upload', methods=['POST'])
def upload_audio_chunk():
    if request.method == 'POST':
        chunk_start = request.headers.get('Chunk-Start')
        chunk_end = request.headers.get('Chunk-End')
        chunk_filename = 'current_chunk.raw'
        chunk_path = os.path.join(UPLOAD_FOLDER, chunk_filename)

        try:
            with open(chunk_path, 'ab') as file:
                file.write(request.data)
                print(f"Received {len(request.data)} bytes with Chunk-Start: {chunk_start}, Chunk-End: {chunk_end}")
        except Exception as e:
            print(f"Failed to write chunk: {e}")
            return 'Failed to write chunk', 500

        if chunk_end == 'true':
            try:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                final_filename = f'recording_{timestamp}.wav'
                final_path = os.path.join(UPLOAD_FOLDER, final_filename)

                data_size = os.path.getsize(chunk_path)
                wav_header = create_wav_header(data_size)

                with open(final_path, 'wb') as wav_file:
                    wav_file.write(wav_header)
                    with open(chunk_path, 'rb') as raw_file:
                        wav_file.write(raw_file.read())

                os.remove(chunk_path)
                print(f"File saved as {final_filename}")

                #音频上传完毕，进入音频转text环节
                # 语音转文字
                audio_path = os.path.join(UPLOAD_FOLDER, final_filename)
                Ask_Text = recognize_speech_from_audio_file(audio_path)
                print("提问：" + Ask_Text)
                # 产生回答
                # 语言模型回答，返回String
                # Answer_Text = generate_dialogue(Ask_Text)
                # print("回答：" + Answer_Text)
                # 语音合成环节，生成本地一个wav
                final_filename = 'temp1.wav';
                return f'{final_filename}', 201
            except Exception as e:
                print(f"Failed to rename file: {e}")
                return 'Failed to rename file', 500

        return 'Chunk received', 200


@app.route('/plays/<filename>')
def fetch_audio_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename, mimetype='audio/wav')

# 根据audio产生text
def recognize_speech_from_audio_file(file_path):
    test = sr.AudioFile(file_path)
    with test as source:
        audioData = r.record(source)
    said=r.recognize_vosk(audioData)
    resu_dict = json.loads(said)
    return resu_dict.get('text', '').replace(" ", "")

# 根据text产生回答
def generate_dialogue(input_text):
    inputs = tokenizer(input_text, return_tensors="pt").to(Yi_model.device)
    outputs = Yi_model.generate(**inputs, max_length=256)
    dialog_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return process_text(dialog_text)

def process_text(input_text):
    # 删除所有空格和换行符，并将-号替换成逗号
    processed_text = input_text.replace(" ", "").replace("\n", "").replace("-", ",")
    return processed_text

if __name__ == '__main__':
    server = pywsgi.WSGIServer(('127.0.0.1', 5000), app)
    server.serve_forever()






