'''
2025.11.08
Blueprints and Views

Flaskr will have two blueprints, one for authentication functions and one for the blog posts functions.


This creates a Blueprint named 'auth'. Like the application object,
  the blueprint needs to know where it’s defined, so __name__ is passed as the second argument.

  The url_prefix will be prepended to all the URLs associated with the blueprint.

Import and register the blueprint from the factory using app.register_blueprint().
Place the new code at the end of the factory function before returning the app.
'''
import functools

from flask import (
    Blueprint, flash, g, redirect, render_template, request, session, url_for
)
from werkzeug.security import check_password_hash, generate_password_hash

# 2025.11.08 webstorm IDE doesn't like this -- being in package dev mode perhaps?
from flaskr.db import get_db

bp = Blueprint('auth', __name__, url_prefix='/auth')


'''
When the user visits the /auth/register URL, the register view will return HTML with a form for them to fill out


@bp.route associates the URL /register with the register view function. 
  When Flask receives a request to /auth/register, 
    it will call the register view and use the return value as the response.
'''
@bp.route('/register', methods=('GET', 'POST'))
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        error = None

        if not username:
            error = 'Username is required.'
        elif not password:
            error = 'Password is required.'

        if error is None:
            try:
                db.execute(
                    "INSERT INTO user (username, password) VALUES (?, ?)",
                    (username, generate_password_hash(password)),
                )
                db.commit()
            except db.IntegrityError:
                error = f"User {username} is already registered."
            else:
                return redirect(url_for("auth.login"))

        flash(error)

    return render_template('auth/register.html')

'''


...
session is a dict that stores data across requests. 
'''
@bp.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        error = None
        user = db.execute(
            'SELECT * FROM user WHERE username = ?', (username,)
        ).fetchone()

        if user is None:
            error = 'Incorrect username.'
        elif not check_password_hash(user['password'], password):
            error = 'Incorrect password.'

        if error is None:
            session.clear()
            session['user_id'] = user['id']
            return redirect(url_for('index'))

        flash(error)

    return render_template('auth/login.html')

'''
before view function
bp.before_app_request() registers a function that runs before the view function, no matter what URL is requested
'''
@bp.before_app_request
def load_logged_in_user():
    user_id = session.get('user_id')

    if user_id is None:
        g.user = None
    else:
        g.user = get_db().execute(
            'SELECT * FROM user WHERE id = ?', (user_id,)
        ).fetchone()

# ...
@bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


'''
decorator

Creating, editing, and deleting blog posts will require a user to be logged in
'''
def login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for('auth.login'))

        return view(**kwargs)

    return wrapped_view
# Next Templates