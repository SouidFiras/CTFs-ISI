FROM python:3.11-slim

# create app user
RUN useradd -ms /bin/bash ctfuser

WORKDIR /home/ctfuser/app

# install deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# copy app
COPY app.py .
COPY database.py .
COPY start.sh .
RUN chmod +x start.sh

# create directories
RUN mkdir -p uploads extracted webroot /flag
COPY flag.txt /flag/flag.txt
RUN chown -R ctfuser:ctfuser /home/ctfuser

USER ctfuser
EXPOSE 5000
CMD ["./start.sh"]
