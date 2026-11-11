"_comment": "Role creation for RT0705 MongoDB collections",
```json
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
})
```

```json
db.createUser({
    user: "rt0705_users",
    pwd: passwordPrompt(),
    roles: [
        {
            role: "rt0705UserRole",
            db: "rt0705_users"
        }
    ]
})
```
db.changeUserPassword("rt0705_app", "mdp")