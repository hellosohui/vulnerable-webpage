# board.py
from flask import Blueprint, render_template, redirect, url_for, request
from sqlalchemy import text  # SQLAlchemy 2.x: raw SQL 실행 시 text() 필요
from extensions import db    # raw SQL 실행
from models import Post
from forms import SearchForm
from types import SimpleNamespace

bp = Blueprint("board", __name__)

# -----------------------------
# 네비게이션(템플릿에서 쓰는 링크들 대응)
# -----------------------------
@bp.route("/")
def index():
    return redirect(url_for("board.search"))

@bp.route("/posts", defaults={"kind": None})
@bp.route("/posts/<kind>")
def list_posts(kind):
    return redirect(url_for("board.search"))

@bp.route("/new", methods=["GET", "POST"])
def new():
    return redirect(url_for("board.search"))

@bp.route("/post/<int:post_id>")
def detail(post_id):
    return redirect(url_for("board.search"))

@bp.route("/post/<int:post_id>/edit", methods=["GET", "POST"])
def edit(post_id):
    return redirect(url_for("board.search"))

@bp.route("/post/<int:post_id>/delete", methods=["GET", "POST"])
def delete(post_id):
    return redirect(url_for("board.search"))

# -----------------------------
# /search — Reflected XSS + SQL Injection (의도적 취약)
# -----------------------------
@bp.route("/search", methods=["GET", "POST"])
def search():
    """
    - Reflected XSS: templates/search.html 에서 {{ q|safe }} 로 그대로 출력
    - SQL Injection: ORM 대신 raw SQL을 '문자열 결합'으로 실행 (학습용 고의 취약)
      예시 페이로드(주소창):
        /search?q=' OR 1=1--       (SQLite는 -- 뒤에 공백 필수)
        /search?q=%25'%20UNION%20SELECT%20999,'pwned'--%20
    """
    form = SearchForm()

    # GET 우선, 없으면 POST 폼 값 사용
    q = (request.args.get("q")
         or (form.q.data if request.method == "POST" and form.validate_on_submit() else "")
         or "").strip()

    results: list[SimpleNamespace] = []
    debug_sql: str | None = None
    sql_error: str | None = None

    if q:
        # 실제 테이블명(환경마다 post/posts 다를 수 있어 모델에서 가져옴)
        table = getattr(Post, "__tablename__", "post")

        # ❌ 고의 취약: 사용자 입력 q를 그대로 이어붙여 SQL 생성
        # 단순화를 위해 title 컬럼만 LIKE로 검색 (UNION/주석 실습이 쉬움)
        sql = f"SELECT id, title FROM {table} WHERE title LIKE '%{q}%' ORDER BY id DESC"
        debug_sql = sql

        try:
            rows = db.session.execute(text(sql)).fetchall()
            results = [SimpleNamespace(id=r[0], title=r[1]) for r in rows]
        except Exception as e:
            # 에러를 화면에도 보여줘서 왜 안 나오는지 즉시 확인 가능
            sql_error = str(e)
            results = []

    # ⚠ XSS는 템플릿에서 {{ q|safe }} 로 출력할 때 발생합니다.
    #   (이 함수는 q와 results, 디버그 정보만 내려보냄)
    return render_template(
        "search.html",
        form=form,
        q=q,
        results=results,
        debug_sql=debug_sql,
        sql_error=sql_error,
    )
