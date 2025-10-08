from app.factory import create_app
from utils.database import db

app = create_app()
with app.app_context():
    db.drop_all()
    db.create_all()
    print('数据库表已重新创建')