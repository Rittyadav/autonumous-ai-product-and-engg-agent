FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends git \
    && apt-get clean && useradd --create-home --uid 10001 relay
WORKDIR /srv/relay
COPY app.py ./
COPY relay ./relay
COPY sample ./sample
COPY public ./public
RUN mkdir /data && chown relay:relay /data
ENV HOST=0.0.0.0 PORT=8080 RELAY_DATA=/data PYTHONDONTWRITEBYTECODE=1
USER relay
EXPOSE 8080
VOLUME ["/data"]
CMD ["python", "app.py"]
