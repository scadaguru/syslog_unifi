FROM python:3.10-alpine

RUN pip3 install requests PyYAML flask

EXPOSE 5142 8085

ADD opensyslog_helper.py opensyslog_syslog.py main_opensyslog.py restful_server.py const.py /

ARG GIT_TAG=unknown
LABEL version=$GIT_TAG
LABEL org.opencontainers.image.source=https://github.com/scadaguru/syslog_unifi

CMD ["python", "-u", "./main_opensyslog.py"]
