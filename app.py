from flask import Flask, render_template, url_for, request
import requests
import os
import uuid
import urllib.parse
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

MODEL = os.getenv("DIFFUSION_MODEL")

if not os.path.exists("static/images"):
    os.makedirs("static/images")

@app.route("/", methods=["GET", "POST"])
def index():
    image_path = None
    error = None
    prompt = None

    if request.method == "POST":
        prompt = request.form.get("prompt")

        if prompt:
            try:
                filename = f"{uuid.uuid4().hex}.jpg"
                filepath = os.path.join("static/images", filename)

                encoded_prompt = urllib.parse.quote(prompt)

                url = f"https://gen.pollinations.ai/image/{encoded_prompt}"

                headers = {
                    "Authorization": f"Bearer {MODEL}"
                }

                params = {
                    "model": "flux",
                    "width": 512,
                    "height": 512,
                    "enhance": "true",
                    "safe": "true"
                }

                response = requests.get(url, headers=headers, params=params, timeout=60)

                print("Status:", response.status_code)

                if response.status_code == 200:
                    with open(filepath, "wb") as f:
                        f.write(response.content)

                    image_path = f"images/{filename}"
                else:
                    error = f"API Error: {response.status_code}"

            except Exception as e:
                error = str(e)

    return render_template(
        "index.html",
        image_url=url_for("static", filename=image_path) if image_path else None,
        prompt=prompt,
        error=error
    )


if __name__ == "__main__":
    app.run(debug=True)
