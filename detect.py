import boto3
from PIL import Image, ImageDraw, ImageFont

BUCKET = "image-labels-bucket-jan1"
REGION = "ap-southeast-2"

def detect_and_draw(image_name):
    rekognition = boto3.client("rekognition", region_name=REGION)
    s3 = boto3.client("s3", region_name=REGION)

    response = rekognition.detect_labels(
        Image={"S3Object": {"Bucket": BUCKET, "Name": image_name}},
        MinConfidence=80
    )

    s3.download_file(BUCKET, image_name, "static/output.jpg")

    image = Image.open("static/output.jpg")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default()

    w, h = image.size

    for label in response["Labels"]:
        for instance in label.get("Instances", []):
            box = instance["BoundingBox"]

            left = box["Left"] * w
            top = box["Top"] * h
            right = left + box["Width"] * w
            bottom = top + box["Height"] * h

            draw.rectangle([(left, top), (right, bottom)], outline="red", width=3)

            text = f"{label['Name']} ({instance['Confidence']:.1f}%)"
            draw.text((left, top - 10), text, fill="red", font=font)

    image.save("static/output.jpg")
