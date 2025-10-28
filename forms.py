# forms.py
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SubmitField, SelectField
from wtforms.validators import DataRequired, Email, Length, EqualTo
from flask_wtf.file import FileField, FileAllowed

ALLOWED_EXTS = [
    "jpg", "jpeg", "png", "gif", "webp",
    "pdf", "txt", "zip", "7z", "rar", "doc", "docx", "ppt", "pptx"
]

class RegisterForm(FlaskForm):
    full_name = StringField("이름", validators=[DataRequired(), Length(min=1, max=50)])
    birthdate = StringField("생년월일(YYYY-MM-DD)", validators=[DataRequired(), Length(min=10, max=10)])
    username = StringField("아이디", validators=[DataRequired(), Length(min=2, max=50)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    phone = StringField("(선택)전화번호", validators=[Length(max=20)])
    password = PasswordField("비밀번호", validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField("비밀번호 확인", validators=[DataRequired(), EqualTo("password")])
    submit = SubmitField("회원가입")

class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("로그인")

class PostForm(FlaskForm):
    kind = SelectField("종류", choices=[("free", "자유게시판"), ("notice", "공지사항")])
    title = StringField("제목", validators=[DataRequired(), Length(max=200)])
    content = TextAreaField("내용", validators=[DataRequired()])
    # 파일은 선택사항
    file = FileField("첨부 파일", validators=[FileAllowed(ALLOWED_EXTS, "허용되지 않는 파일 형식입니다.")])
    submit = SubmitField("등록")

class SearchForm(FlaskForm):
    q = StringField("검색어", validators=[DataRequired()])
    submit = SubmitField("검색")
