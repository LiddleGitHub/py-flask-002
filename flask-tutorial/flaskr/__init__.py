'''
2025.11.08 copy and paste from tutorial
https://flask.palletsprojects.com/en/stable/tutorial/factory/


$ flask --app flaskr init-db
'''
import os

from flask import Flask


def create_app(test_config=None):
    # create and configure the app
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY='dev',
        DATABASE=os.path.join(app.instance_path, 'flaskr.sqlite'),
    )

    if test_config is None:
        # load the instance config, if it exists, when not testing
        app.config.from_pyfile('config.py', silent=True)
    else:
        # load the test config if passed in
        app.config.from_mapping(test_config)

    # ensure the instance folder exists
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    # a simple page that says hello
    @app.route('/hello')
    def hello():
        return 'Hello, World!'

    '''
    Register with the Application
    '''
    from . import db
    db.init_app(app)

    '''
    Flaskr will have two blueprints, one for authentication functions and one for the blog posts functions.
    '''
    from . import auth
    app.register_blueprint(auth.bp)


    '''
    blog|templates| index root /
    '''
    from . import blog
    app.register_blueprint(blog.bp)
    app.add_url_rule('/', endpoint='index')

    return app
    # Next: The First View: Register
