// Switch to the target database (this implicitly creates the database)
db = db.getSiblingDB('rt0705_video');

// Explicitly create the collections
db.createCollection('movies');
db.createCollection('series');

// Create the custom role
db.createRole({
    role: "rt0705CollectionsRole",
    privileges: [
        {
            resource: { db: "rt0705_video", collection: "movies" },
            actions: ["find", "insert", "update", "remove", "createIndex"]
        },
        {
            resource: { db: "rt0705_video", collection: "series" },
            actions: ["find", "insert", "update", "remove", "createIndex"]
        }
    ],
    roles: []
});

// Create the app user and assign the role
db.createUser({
    user: "rt0705_api",
    pwd: process.env.MONGO_API_PASSWORD,
    roles: [
        { role: "rt0705CollectionsRole", db: "rt0705_video" }
    ]
});