
db = db.getSiblingDB('rt0705_users');

db.createCollection('users');

db.createRole({
    role: "rt0705UserRole",
    privileges: [
        {
            resource: {
                db: "rt0705_users",
                collection: "users"
            },
            actions: [
                "find",
                "insert",
                "update",
                "remove",
                "createIndex"
            ]
        }
    ],
    roles: []
});

db.createUser({
    user: "rt0705_users",
    pwd: process.env.MONGO_USERS_PASSWORD,
    roles: [
        {
            role: "rt0705UserRole",
            db: "rt0705_users"
        }
    ]
});