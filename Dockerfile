FROM ubuntu:18.04

RUN apt-get -y update
RUN apt-get -y install wget
RUN apt-get -y install software-properties-common
RUN apt-get -y install python3
RUN apt-get -y install python3-dev libxml2-dev libxslt1-dev libldap2-dev libsasl2-dev libtiff5-dev libjpeg8-dev libopenjp2-7-dev zlib1g-dev libfreetype6-dev liblcms2-dev libwebp-dev libharfbuzz-dev libfribidi-dev libxcb1-dev libpq-dev
RUN apt-get -y install python3-pip
RUN apt-get install --no-install-recommends -y postgresql-client
RUN mkdir /app
WORKDIR /app
VOLUME /app
VOLUME /mnt/addons
RUN pip3 install setuptools wheel Babel==2.6.0 \
                                  chardet==3.0.4 \
                                  decorator==4.3.0 \
                                  docutils==0.14 \
                                  ebaysdk==2.1.5 \
                                  gevent==1.1.2 \
                                  greenlet==0.4.10 \
                                  Jinja2==2.10.1 \
                                  libsass==0.17.0 \
                                  lxml==3.7.1 \
                                  Mako==1.0.7 \
                                  MarkupSafe==1.1.0 \
                                  mock==2.0.0 \
                                  num2words==0.5.6 \
                                  ofxparse==0.19 \
                                  passlib==1.7.1 \
                                  Pillow==5.4.1 \
                                  polib==1.1.0 \
                                  psutil==5.6.6 \
                                  psycopg2==2.7.7 \
                                  pydot==1.4.1 \
                                  python-ldap==3.1.0 \
                                  pyparsing==2.2.0 \
                                  PyPDF2==1.26.0 \
                                  pyserial==3.4 \
                                  python-dateutil==2.7.3 \
                                  pytz==2019.1 \
                                  pyusb==1.0.2 \
                                  qrcode==6.1 \
                                  reportlab==3.5.13 \
                                  requests==2.21.0 \
                                  zeep==3.2.0 \
                                  vatnumber==1.2 \
                                  vobject==0.9.6.1 \
                                  Werkzeug==0.14.1 \
                                  XlsxWriter==1.1.2 \
                                  xlwt==1.3.* \
                                  xlrd==1.1.0
EXPOSE 8069
EXPOSE 8071
EXPOSE 8072
CMD [ "python3", "./odoo-bin", "--addons-path=addons,/mnt/addons", "-i base", "--db_host=db", "--db_user=odoo", "--db_password=odoo"]
