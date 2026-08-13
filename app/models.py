from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash,check_password_hash
from app import db
class User(UserMixin,db.Model):
    id=db.Column(db.Integer,primary_key=True); name=db.Column(db.String(100),nullable=False)
    email=db.Column(db.String(150),unique=True,nullable=False,index=True); password_hash=db.Column(db.String(255),nullable=False)
    created_at=db.Column(db.DateTime,default=datetime.utcnow)
    documents=db.relationship('Document',backref='owner',cascade='all,delete-orphan',lazy=True)
    def set_password(self,p): self.password_hash=generate_password_hash(p)
    def check_password(self,p): return check_password_hash(self.password_hash,p)
class Document(db.Model):
    id=db.Column(db.Integer,primary_key=True); filename=db.Column(db.String(255),nullable=False)
    summary=db.Column(db.Text,nullable=False); topics_json=db.Column(db.Text,default='[]'); questions_json=db.Column(db.Text,default='[]'); mcqs_json=db.Column(db.Text,default='[]')
    word_count=db.Column(db.Integer,default=0); created_at=db.Column(db.DateTime,default=datetime.utcnow)
    user_id=db.Column(db.Integer,db.ForeignKey('user.id'),nullable=False)
