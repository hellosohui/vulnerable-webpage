import os
from flask import Flask, send_from_directory, redirect, url_for
from extensions import db, login_manager
from auth import bp as auth_bp
from board import bp as board_bp


def create_app():
    app = Flask(__name__)

    # === 기본 설정 ===
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret")
    app.config["SITE_NAME"] = "내 커뮤니티"

    # ✅ DB를 앱 폴더 안 '절대경로'로 고정
    db_path = os.path.join(app.root_path, "app.db")
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["WTF_CSRF_ENABLED"] = True

    # === 파일 업로드 설정 ===
    app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "uploads")
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16MB
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # === 확장 초기화 ===
    db.init_app(app)
    login_manager.init_app(app)

    # === 블루프린트 등록 ===
    app.register_blueprint(auth_bp)
    app.register_blueprint(board_bp)  # board 블루프린트의 /search 사용

    # 업로드 파일 서빙
    @app.route("/uploads/<path:filename>")
    def uploads(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename, as_attachment=False)

    # ✅ 루트로 오면 검색 페이지로 보내기 (prefix 유무와 관계없이 동작)
    @app.route("/")
    def index():
        return redirect(url_for("board.search"))

    # DB 테이블 생성
    with app.app_context():
        db.create_all()

    return app


app = create_app()
