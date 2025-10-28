# auth.py
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from extensions import db
from models import User
from forms import RegisterForm, LoginForm

bp = Blueprint("auth", __name__, url_prefix="/auth")

@bp.route("/register", methods=["GET","POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("board.index"))

    form = RegisterForm()
    if form.validate_on_submit():
        # 이메일 또는 아이디 중복 체크
        exists = User.query.filter(
            (User.email == form.email.data) | (User.username == form.username.data)
        ).first()
        if exists:
            flash("이미 사용 중인 이메일 또는 아이디입니다.", "danger")
            return render_template("auth/register.html", form=form)

        # 생년월일 파싱
        try:
            bdate = datetime.strptime(form.birthdate.data, "%Y-%m-%d").date()
        except ValueError:
            flash("생년월일 형식은 YYYY-MM-DD 입니다.", "danger")
            return render_template("auth/register.html", form=form)

        user = User(
            email=form.email.data,
            username=form.username.data,
            full_name=form.full_name.data,
            birthdate=bdate,
            phone=(form.phone.data or None),
        )
        user.set_password(form.password.data)
        db.session.add(user); db.session.commit()

        flash("회원가입 완료! 로그인해 주세요.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form=form)

@bp.route("/login", methods=["GET","POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("board.index"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if not user or not user.check_password(form.password.data):
            flash("이메일 또는 비밀번호가 올바르지 않습니다.", "danger")
            return render_template("auth/login.html", form=form)

        login_user(user)
        flash("로그인 성공!", "success")
        next_url = request.args.get("next")
        return redirect(next_url or url_for("board.index"))

    return render_template("auth/login.html", form=form)

@bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("로그아웃 되었습니다.", "info")
    return redirect(url_for("board.index"))
