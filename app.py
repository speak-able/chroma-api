"""
크로마키 제거 API (Flask + PIL)
Render.com에 배포

POST /remove-chroma
Body: { "image": "base64 encoded PNG" }
Response: { "image": "base64 encoded PNG with transparent background" }
"""

import os
import io
import base64
from flask import Flask, request, jsonify
from flask_cors import CORS
from PIL import Image

app = Flask(__name__)
CORS(app)

# 크로마키 설정
CHROMA_KEY_COLOR = (0, 255, 0)  # #00FF00
CHROMA_TOLERANCE = 60


def remove_chroma_key(image_data: bytes) -> bytes:
    """크로마키(녹색) 배경을 투명으로 변환 + 가장자리 녹색 잔여물 제거"""
    img = Image.open(io.BytesIO(image_data)).convert("RGBA")
    pixels = img.load()
    width, height = img.size

    # 1단계: 순수 녹색 배경 → 투명
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if (abs(r - CHROMA_KEY_COLOR[0]) < CHROMA_TOLERANCE and
                abs(g - CHROMA_KEY_COLOR[1]) < CHROMA_TOLERANCE and
                abs(b - CHROMA_KEY_COLOR[2]) < CHROMA_TOLERANCE):
                pixels[x, y] = (0, 0, 0, 0)

    # 2단계: 가장자리 녹색 오염 제거 (color decontamination)
    img2 = img.copy()
    pixels2 = img2.load()

    for y in range(1, height - 1):
        for x in range(1, width - 1):
            r, g, b, a = pixels[x, y]
            if a > 0:  # 불투명 픽셀만
                # 주변에 투명 픽셀이 있는지 확인 (가장자리인지)
                neighbors = [
                    pixels[x - 1, y], pixels[x + 1, y],
                    pixels[x, y - 1], pixels[x, y + 1]
                ]
                has_transparent_neighbor = any(n[3] == 0 for n in neighbors)

                if has_transparent_neighbor:
                    # 녹색 성분이 비정상적으로 높으면 줄이기
                    if g > r + 30 and g > b + 30:
                        new_g = max(0, min(255, (r + b) // 2))
                        pixels2[x, y] = (r, new_g, b, a)

    # PNG로 저장
    output = io.BytesIO()
    img2.save(output, format="PNG")
    return output.getvalue()


@app.route('/health', methods=['GET'])
def health():
    """헬스 체크"""
    return jsonify({"status": "ok"})


@app.route('/remove-chroma', methods=['POST'])
def remove_chroma():
    """크로마키 제거 API"""
    try:
        data = request.get_json()

        if not data or 'image' not in data:
            return jsonify({"error": "No image provided", "success": False}), 400

        # Base64 디코딩
        image_data = base64.b64decode(data['image'])

        # 크로마키 제거
        result = remove_chroma_key(image_data)

        # Base64 인코딩하여 반환
        result_base64 = base64.b64encode(result).decode('utf-8')

        return jsonify({
            "image": result_base64,
            "success": True
        })

    except Exception as e:
        return jsonify({
            "error": str(e),
            "success": False
        }), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
