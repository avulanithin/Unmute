# Unmute (Phase 1: Environment Setup)

A prototype for sign-language-to-voice translation.

## Stack

- Backend: Flask (Python 3.x)
- Frontend: React (Create React App)
- Database: MongoDB Atlas
- Storage: AWS S3
- ML/Media Libraries: TensorFlow, MediaPipe, OpenCV
- Other libs: Flask-CORS, Axios, React-Webcam

## Project Structure

```
unmute/
  ├── backend/
  │    ├── app.py
  │    ├── requirements.txt
  │    ├── models/
  │    └── utils/
  ├── frontend/
  │    ├── src/
  │    ├── public/
  │    └── package.json
  ├── data/
  ├── models/
  └── README.md
```

## Environment Variables (placeholders)

Create a `.env` (or configure in your deployment environment) with:

```
MONGO_URI=
AWS_BUCKET_NAME=
AWS_REGION=
```

## Backend

Prereqs: Python 3.x

```powershell
cd unmute/backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

This starts Flask on http://127.0.0.1:5000 and the root path `/` returns:

```
Unmute backend is running
```

## Frontend

Prereqs: Node.js 16+ (ideally 18+)

Install dependencies (first run only), then start the dev server:

```powershell
cd unmute/frontend
npm install
npm start
```

This opens the React app at http://localhost:3000. You should see a live webcam preview and a "Capture Frame" button that logs to the console.

## Notes

- This is a Phase 1 scaffold. The `/predict` API returns a placeholder JSON message for now.
- TensorFlow/MediaPipe/OpenCV are listed in dependencies but not yet used by `app.py` in this phase.
- Next phases will integrate the model, MongoDB Atlas, and AWS S3.
