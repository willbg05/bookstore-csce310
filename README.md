```bash
brew services start mysql@8.4
```


## TODO List
- [x] Java user authentication wiring (login/logout)
- [ ] Java user registration wiring
- [ ] Java manager login wiring

## List of python dependencies
- jinja
- pathlib
- reflex
- flask
- bson
- pymongo
- tbd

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