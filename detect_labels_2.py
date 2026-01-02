import boto3
from PIL import ImageFont

from PIL import Image, ImageDraw

# ---------- CONFIG ----------
BUCKET = "image-labels-bucket-jan1"
IMAGE_NAME = "IMG_9789.JPG"          # change if inside folder
REGION = "ap-southeast-2"
# ----------------------------

rekognition = boto3.client(
    'rekognition',
    region_name='ap-southeast-2'
)

response = rekognition.detect_labels(
    Image={
        'S3Object': {
            'Bucket':'image-labels-bucket-jan1',
            'Name':'IMG_9789.JPG'
        }
    },
    MaxLabels=10,
    MinConfidence=80
)

# Download image locally (only once)
s3 = boto3.client('s3', region_name='ap-southeast-2')
s3.download_file('image-labels-bucket-jan1', 'IMG_9789.JPG', "input.jpg")

# Open image
image = Image.open("input.jpg")
img_width, img_height = image.size
draw = ImageDraw.Draw(image)

print("Detected Objects with Bounding Boxes:\n")

font = ImageFont.load_default()

for label in response['Labels']:
    for instance in label.get('Instances', []):
        box = instance['BoundingBox']

        left = box['Left'] * img_width
        top = box['Top'] * img_height
        width = box['Width'] * img_width
        height = box['Height'] * img_height

        right = left + width
        bottom = top + height

        # Draw bounding box
        draw.rectangle(
            [(left, top), (right, bottom)],
            outline="red",
            width=3
        )

        text = f"{label['Name']} ({instance['Confidence']:.2f}%)"

        # Draw label background
        text_width, text_height = draw.textsize(text, font=font)
        draw.rectangle(
            [(left, top - text_height - 4), (left + text_width + 4, top)],
            fill="red"
        )

        # Draw text
        draw.text(
            (left + 2, top - text_height - 2),
            text,
            fill="white",
            font=font
        )
