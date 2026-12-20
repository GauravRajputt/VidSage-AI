# EchoNote
Open index.html in your browser for an offline sample. The sample uses fictional content. No uploads or AI calls occur there.

## Connect your project
1. Back up your project. Copy web.py, index.html and requirements-web.txt beside your existing main.py. The included main.py removes transcript logging. You can keep your own version if you remove that print line. Keep core/, utils/, any supporting files and your original dependencies in place.
2. Activate the Python environment where your CLI already works. Run python -m pip install -r requirements-web.txt and python -m pip check. Confirm python main.py works with a short clip. Keep your provider keys in a local .env. Install FFmpeg if required by your processor.
3. Set a unique random ASCII password of 16+ characters in the terminal. APP_PASSWORD is read from the process environment before .env loads.

   macOS or Linux
   `export APP_PASSWORD='your-long-random-password'`

   Windows PowerShell
   `$env:APP_PASSWORD='your-long-random-password'`

4. Run python -m uvicorn web:app --port 8000 and visit http://127.0.0.1:8000 with username admin. Check Live mode, submit a short file, then test a YouTube link. Ask a question and download notes. The example stays visible until analysis succeeds.
5. If you only want to run the sample server, install requirements-web.txt and set DEMO=1 in your shell. Unset it before live use.

## Deploy a private personal instance on Render
1. Merge .gitignore and .dockerignore into your project. Copy Dockerfile. Supply a requirements.txt with your CLI dependencies. Adjust Python 3.11 and OS packages in Dockerfile to match your working environment. Check the build locally with docker build -t echonote . and docker run --rm -p 127.0.0.1:8000:8000 --env-file .env -e APP_PASSWORD echonote
2. Review files before committing to a private GitHub repo. Exclude secrets, recordings, local indexes and credentials. Place Dockerfile alongside web.py at the repo root.
3. In Render choose New > Web Service, connect the repo and choose Docker. Set APP_PASSWORD and all provider settings from .env under Environment. Leave DEMO unset. Use a TCP health check (leave HTTP path blank). Choose enough RAM and CPU for your models.
4. Deploy, open the HTTPS URL and sign in. Verify a short recording and chat before trying longer videos. Some hosts block YouTube downloads. Use an authorized file upload if needed.
5. Keep one worker and one instance. Only one analysis runs at a time. Chat chains stay in memory, expire for access after one hour and are purged on later requests, eviction or restart. Only the latest five are retained. Reloading loses the current page. Download notes to keep them.

## Limits
For one trusted owner. Basic auth requires HTTPS outside localhost. Review how core and utils store chunks, transcripts and vector indexes before handling sensitive data. Only the temporary uploaded source is automatically removed by web.py. Check provider privacy terms. Confirm process_input accepts the extensions listed in index.html and web.py and returns usable chunks for temporary paths. JSON-compatible result fields are expected except rag_chain.
Uploads are checked against 100 MiB after multipart parsing. Configure host request limits. Long synchronous requests can exceed proxy timeouts. Before opening to multiple users add per-user storage and authentication, rate limits, isolated media processing and queued background jobs with progress polling.
