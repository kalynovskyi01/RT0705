"_comment": "Role creation for RT0705 MongoDB collections",
```json
db.createRole({
    role: "rt0705CollectionsRole",
    privileges: [
        {
            resource: {
                db: "rt0705_video",
                collection: "movies"
            },
            actions: [
                "find",
                "insert",
                "update",
                "remove",
                "createIndex"
            ]
        },
        {
            resource: {
                db: "rt0705_video",
                collection: "series"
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
})
```

```json
db.createUser({
    user: "rt0705_app",
    pwd: passwordPrompt(),
    roles: [
        {
            role: "rt0705CollectionsRole",
            db: "rt0705_video"
        }
    ]
})
```
db.changeUserPassword("rt0705_app", "mdp")