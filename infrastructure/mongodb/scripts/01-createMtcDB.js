db.getSiblingDB("admin").createUser({user: "dbadmin", pwd: "password", roles: ["readWriteAnyDatabase"]});
db.getSiblingDB("mtc").createUser({user: "dbadmin", pwd: "password", roles: ["readWrite"]});