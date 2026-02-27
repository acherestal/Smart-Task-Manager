from datetime import date, timedelta
from app import app, db, User, Project, Task

with app.app_context():
    db.drop_all()
    db.create_all()

    demo = User(username="demo", email="demo@example.com")
    demo.set_password("password123")
    db.session.add(demo)
    db.session.commit()

    bootcamp = Project(name="Bootcamp", user_id=demo.id)
    job = Project(name="Job Search", user_id=demo.id)
    db.session.add_all([bootcamp, job])
    db.session.commit()

    tasks = [
        Task(title="Finish MVP discussion post", deadline=date.today()+timedelta(days=2), importance_level=5, user_id=demo.id, project_id=bootcamp.id),
        Task(title="Build Projects CRUD", deadline=date.today()+timedelta(days=5), importance_level=4, user_id=demo.id, project_id=bootcamp.id),
        Task(title="Apply to 5 roles", deadline=date.today()+timedelta(days=1), importance_level=4, user_id=demo.id, project_id=job.id),
    ]
    for t in tasks:
        t.compute_priority()

    db.session.add_all(tasks)
    db.session.commit()

    print("Seeded! Login: demo@example.com / password123")
