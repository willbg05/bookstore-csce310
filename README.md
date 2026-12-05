# BookBag.py Setup
### Java Authentication Service
To run the java authentication service, navigate to the project root in the terminal, and then run:
```bash
mvn -f auth-service/pom.xml compile \
  org.codehaus.mojo:exec-maven-plugin:3.5.0:java \
  -Dexec.mainClass=auth.AuthServer
```

### Flask Backend API
To run the Flask backend api, navigate to the project root in the terminal, and then run:
```bash
PYTHONPATH=backend/src python -m flask --app app.main:app run --port 5000
```

### Reflex Frontend App
To run the Reflex frontend app, navigate to the `frontend` directory in the terminal, and then run:
```bash
reflex run
```

### Databases
In order for the application to work, you need to have both `mysql` and `mongodb` running. For `mysql`, the process varies from machine to machine, but if you are on MacOS using homebrew, the relevant terminal command would be:
```bash
brew services start mysql@8.4
```
For `mongodb`, first make sure you have `mongosh` installed by your terminal package manager. Then go to the MongoDb Atlas page online and login. Make sure your project has your current IP configured for access. Finally in your terminal, from the project root, run:
```bash
mongosh "<YOUR MONGODB CLUSTER URL HERE>" --apiVersion 1 --username bookstore_mgdb
```
It will prompt you for your password, and then you'll be set.

### Install Dependencies
To install all of the necessary python dependencies, navigate to the project root, and first make sure the virtual environment is active. If you have not created a virtual environment yet:
```bash
python3 -m venv .venv
```
After you have created your virtual environment, or if you had a pre-existing environment:
```bash
source .venv/bin/activate
```
Finally, install all of the dependencies with:
```bash
python -m pip install -r requirements.txt
```

Once you have completed these steps, check to make sure there are no dependency conflicts with:
```bash
python -m pip check
```
If everything is correctly configured, you should recieve the output:
```text
No broken requirements found.
```

### Building the App
To build the executable, with your virtual environment active, navigate to the `desktop` directory, and then run:
```bash
python setup.py py2app
```
Once the executable is built, to run the application, use the following terminal command (while still in the `desktop` directory):
```bash
open dist/BookBag.app
```

### Adding Seed Data
To add seed data for demoing to the relevant databases, first make sure your virtual environment is correctly configured and active. Then, make sure you have all of the correct environmental variables and run (from the project root):
```bash
set -a
source .env
set +a
```
Then run the python data seeding script in the terminal from the project root with:
```bash
PYTHONPATH=backend/src python database/seed_demo.py
```

### Latency Testing
First disable the email billing navigate to the prject root and use the command:
```bash
SMTP_HOST= PYTHONPATH=backend/src python -m flask \
--app app.main:app run --port 5000
```