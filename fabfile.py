from fabric.contrib.files import exists
from fabric.api import cd, local, run,warn_only
from fabric.operations import sudo

REPO_URL = 'git@github.com:mugagambi/leo_v2.git'


def deploy():
    site_folder = f'/home/lex/leo_v2'
    run(f'mkdir -p {site_folder}')
    with cd(site_folder):
        _get_latest_source()
        _reload_command()
        _update_packages()
        _reload_command()


def _get_latest_source():
    if exists('.git'):
        run('git fetch')
    else:
        run(f'git clone {REPO_URL} .')
    current_commit = local("git log -n 1 --format=%H", capture=True)
    run(f'git reset --hard {current_commit}')


def _reload_command():
    sudo('supervisorctl restart odoo')


def _update_packages():
    with warn_only():
        run(
            "/home/lex/odoo_env/bin/python /home/lex/odoo/odoo-bin -c /home/lex/odoo.conf -u base "
            "--no-database-list -d leo --http-port 8070 --longpolling-port 8073 --stop-after-init"
        )
