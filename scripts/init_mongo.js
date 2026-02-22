db.createUser({
  user: process.env.MONGO_INITDB_ROOT_USERNAME,
  pwd: process.env.MONGO_INITDB_ROOT_PASSWORD,
  roles: [{
    role: "root",
    db: "admin"
  }]
});

db = db.getSiblingDB(process.env.MONGO_INITDB_DATABASE);

db.createCollection("test_collection");
