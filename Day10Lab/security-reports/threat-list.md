1\. \*\*Password theft or database exposure\*\* — Store only salted password hashes using Argon2; never log or return passwords or hashes.

2\. \*\*Stolen or forged access tokens\*\* — Sign JWTs with a strong secret stored outside source control, restrict accepted algorithms, and validate token expiry and signature.

3\. \*\*Broken access control / IDOR\*\* — Derive the acting user from the verified token, restrict employees to their own tickets, and require the agent role for cross-user access.

4\. \*\*Privilege escalation during registration or ticket creation\*\* — Accept only allowed request fields; assign employee role and ticket ownership on the server instead of trusting client-supplied role or user IDs.

5\. \*\*Vulnerable dependencies or insecure configuration\*\* — Audit Python and JavaScript dependencies, run Bandit, fix findings, and keep secrets and debug settings out of production configuration.

