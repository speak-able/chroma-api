# 크로마키 제거 API

녹색(#00FF00) 배경을 투명으로 변환하는 Flask API.
Render.com 무료 티어에 배포.

## 배포 방법

### 1. GitHub에 푸시
```bash
cd services/chroma-api
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/speak-able/chroma-api.git
git push -u origin main
```

### 2. Render 대시보드에서 연결
1. https://dashboard.render.com 접속
2. New → Web Service
3. GitHub 저장소 연결: `speak-able/chroma-api`
4. 설정:
   - Name: `chroma-api`
   - Runtime: Python
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
5. Create Web Service

### 3. 배포 완료 후 URL
`https://chroma-api.onrender.com`

## API 사용법

### 헬스 체크
```bash
curl https://chroma-api.onrender.com/health
```

### 크로마키 제거
```bash
curl -X POST https://chroma-api.onrender.com/remove-chroma \
  -H "Content-Type: application/json" \
  -d '{"image": "BASE64_ENCODED_PNG"}'
```

### 응답
```json
{
  "image": "BASE64_ENCODED_PNG_WITH_TRANSPARENT_BG",
  "success": true
}
```

## 로컬 테스트
```bash
pip install -r requirements.txt
python app.py
# http://localhost:5000
```

## 크로마키 설정
- 색상: #00FF00 (순수 녹색)
- 허용 범위: 60 (RGB 각각 ±60)
- 가장자리 녹색 잔여물 자동 제거
