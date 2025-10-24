# Important imports
from app import app
from flask import request, render_template, flash, redirect, url_for
import os
import uuid
from skimage.metrics import structural_similarity
import imutils
import cv2
from PIL import Image

# Function to check allowed file extensions
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# Route to home page
@app.route("/", methods=["GET", "POST"])
def index():

	# Execute if request is get
	if request.method == "GET":
	    return render_template("index.html")

	# Execute if reuqest is post
	if request.method == "POST":
                # Check if a file was uploaded
                if 'file_upload' not in request.files:
                    flash('No file part')
                    return redirect(request.url)
                file_upload = request.files['file_upload']
                # If the user does not select a file, the browser submits an
                # empty file without a filename.
                if file_upload.filename == '':
                    flash('No selected file')
                    return redirect(request.url)
                if file_upload and allowed_file(file_upload.filename):
                    # Generate a unique filename
                    filename = str(uuid.uuid4()) + os.path.splitext(file_upload.filename)[1]

                    # Resize and save the uploaded image
                    uploaded_image = Image.open(file_upload).resize(app.config['IMAGE_DIMENSIONS'])
                    uploaded_image.save(os.path.join(app.config['INITIAL_FILE_UPLOADS'], filename))

                    # Resize and save the original image to ensure both uploaded and original matches in size
                    original_image = Image.open(os.path.join(app.config['EXISTNG_FILE'], 'image.jpg')).resize(app.config['IMAGE_DIMENSIONS'])
                    original_image.save(os.path.join(app.config['EXISTNG_FILE'], 'image.jpg'))

                    # Read uploaded and original image as array
                    original_image_cv = cv2.imread(os.path.join(app.config['EXISTNG_FILE'], 'image.jpg'))
                    uploaded_image_cv = cv2.imread(os.path.join(app.config['INITIAL_FILE_UPLOADS'], filename))

                    # Convert image into grayscale
                    original_gray = cv2.cvtColor(original_image_cv, cv2.COLOR_BGR2GRAY)
                    uploaded_gray = cv2.cvtColor(uploaded_image_cv, cv2.COLOR_BGR2GRAY)

                    # Calculate structural similarity
                    (score, diff) = structural_similarity(original_gray, uploaded_gray, full=True)
                    diff = (diff * 255).astype("uint8")

                    # Calculate threshold and contours
                    thresh = cv2.threshold(diff, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]
                    cnts = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                    cnts = imutils.grab_contours(cnts)

                    # Draw contours on image
                    for c in cnts:
                        (x, y, w, h) = cv2.boundingRect(c)
                        cv2.rectangle(original_image_cv, (x, y), (x + w, y + h), (0, 0, 255), 2)
                        cv2.rectangle(uploaded_image_cv, (x, y), (x + w, y + h), (0, 0, 255), 2)

                    # Save all output images (if required)
                    cv2.imwrite(os.path.join(app.config['GENERATED__FILE'], 'image_original.jpg'), original_image_cv)
                    cv2.imwrite(os.path.join(app.config['GENERATED_FILE'], 'image_uploaded.jpg'), uploaded_image_cv)
                    cv2.imwrite(os.path.join(app.config['GENERATED_FILE'], 'image_diff.jpg'), diff)
                    cv2.imwrite(os.path.join(app.config['GENERATED_FILE'], 'image_thresh.jpg'), thresh)
                    return render_template('index.html',pred=str(round(score*100,2)) + '%' + ' correct')
                else:
                    flash('Invalid file type')
                    return redirect(request.url)

# Main function
if __name__ == '__main__':
    app.run(debug=True)
