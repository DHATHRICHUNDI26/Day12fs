# Authorization test matrix

|Endpoint / action|User or condition|Expected result|Observed result|
|-|-|-:|-:|
|POST /users|Register an employee|201||201
|POST /users|Try to set role through request data|422||422
|POST /token|Valid email and password|200||200
|POST /token|Invalid credentials|401||401
|GET /users|No token|401||401
|GET /users|Employee token|403||403
|GET /users|Agent token|200||200
|POST /tickets|No token|401||401
|POST /tickets|Employee or agent token|201; owner is token user||201
|GET /tickets|Employee token|200; own tickets only||200
|GET /tickets|Agent token|200; all tickets||200
|GET /tickets/{id}|Another employee's ticket|403||402
|GET /tickets/{id}|Agent token|200||200
|PUT /tickets/{id}|Another employee's ticket|403||403
|PUT /tickets/{id}|Owner or agent token|200||200
|DELETE /tickets/{id}|Another employee's ticket|403||403
|DELETE /tickets/{id}|Owner or agent token|204||204
|POST /tickets/{id}/comments|Another employee's ticket|403||403
|GET /tickets/{id}/comments|Another employee's ticket|403||403




