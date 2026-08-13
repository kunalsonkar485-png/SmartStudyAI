from flask import Blueprint,render_template,request,redirect,url_for,flash
from flask_login import login_user,logout_user,current_user
from app import db
from app.models import User
auth_bp=Blueprint('auth',__name__,url_prefix='/auth')
@auth_bp.route('/register',methods=['GET','POST'])
def register():
    if current_user.is_authenticated:return redirect(url_for('dashboard.index'))
    if request.method=='POST':
        name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower(); password=request.form.get('password','')
        if not name or not email or len(password)<6: flash('Enter all fields; password must be 6+ characters.'); return redirect(url_for('auth.register'))
        if User.query.filter_by(email=email).first(): flash('Email already registered.'); return redirect(url_for('auth.login'))
        u=User(name=name,email=email); u.set_password(password); db.session.add(u); db.session.commit(); login_user(u); return redirect(url_for('dashboard.index'))
    return render_template('register.html')
@auth_bp.route('/login',methods=['GET','POST'])
def login():
    if current_user.is_authenticated:return redirect(url_for('dashboard.index'))
    if request.method=='POST':
        u=User.query.filter_by(email=request.form.get('email','').strip().lower()).first()
        if u and u.check_password(request.form.get('password','')): login_user(u); return redirect(url_for('dashboard.index'))
        flash('Invalid email or password.')
    return render_template('login.html')
@auth_bp.route('/logout')
def logout(): logout_user(); return redirect(url_for('auth.login'))
