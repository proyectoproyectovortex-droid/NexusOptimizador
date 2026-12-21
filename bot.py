import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]
DEFAULT_VIDEO_ID = "0GFE6gnjBkw"


def get_youtube_client():
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w", encoding="utf-8") as f:
            f.write(creds.to_json())
    return build("youtube", "v3", credentials=creds)


def post_comment(youtube, video_id: str, text: str):
    body = {
        "snippet": {
            "videoId": video_id,
            "topLevelComment": {
                "snippet": {
                    "textOriginal": text
                }
            }
        }
    }
    response = youtube.commentThreads().insert(part="snippet", body=body).execute()
    return response["id"]


if __name__ == "__main__":
    video_id = (os.getenv("VIDEO_ID") or input(f"ID del video [{DEFAULT_VIDEO_ID}]: ")).strip() or DEFAULT_VIDEO_ID
    comment = (os.getenv("COMMENT_TEXT") or input("Comentario: ")).strip()
    if not comment:
        raise SystemExit("El comentario no puede estar vacío.")
    youtube = get_youtube_client()
    comment_id = post_comment(youtube, video_id, comment)
    print(f"Comentario publicado. ID: {comment_id}")
