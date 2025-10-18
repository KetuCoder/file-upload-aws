from flask import Flask, render_template, request
import boto3
import os
from werkzeug.utils import secure_filename

# Config
S3_BUCKET = 'my-upload-bucket-project'
SNS_TOPIC_ARN = 'arn:aws:sns:us-east-1:622778846283:file-upload-topic'
UPLOAD_FOLDER = 'uploads'

# AWS Clients
s3 = boto3.client('s3')
sns = boto3.client('sns')

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return 'No file part', 400

    file = request.files['file']

    if file.filename == '':
        return 'No selected file', 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    file.save(filepath)

    try:
        # Upload to S3
        s3.upload_file(filepath, S3_BUCKET, filename)

        # SNS Notification
        message = f"The file '{filename}' was uploaded to S3 bucket '{S3_BUCKET}'."
        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Message=message,
            Subject="File Upload Successful"
        )

        return f"File uploaded successfully and notification sent for {filename}!"

    except Exception as e:
        return f"Error: {str(e)}", 500
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80)