ADR1: Code decides, Claude explains
Status: Accepted
Context: The app must put bad invoices on HOLD. A wrong decision can cost real money. An AI model can give different answers to the same question.
Decision: Python rules in match.py decide OK or HOLD. Claude only explains an invoice that is already on HOLD.
Not chosen: Let Claude read the files and decide. It is less predictable, harder to test, and costs money for every invoice.
Result, good: The same data always gives the same decision, and tests can prove it. If Claude is down, /match still works.
Result, bad: Each new kind of problem needs a new rule in code. Claude's explanation can still be wrong, so we must test it.


ADR2: /Match & /EXPLAIN requires a password
Status: Accepted
Context: The app will be online. Without a password, anyone could see our private data in /match, and spend our api tokens with /explain.
Decision: We will ask for APP_KEY in the x-app-key header on both pages. ANTHROPIC_API_KEY for claude api in /explain
Not chosen: No password, because private data would leak. Everyone has a unique password, lengthy implementation
Results, Good: Only people with APP_KEY can see the data or spend our API tokens.
Result, bad: Everyone shares one password. If it leaks, a stranger cansee our data and spend our tokens. 
We also cannot see who made each call.


ADR3: Run the app in a Cloudflare Container
Status: Accepted
Context: The app will be hosted online. Due to the dependencies we need to run it using Docker or workers for the python environment. Hosting a docker container will cost about $5 a month. 
Not chosen: Python Worker. The free plan allows only 10 ms of CPU time per request, and we must change our code.
Decision: We will pack the app in a Docker image and run it in a Cloudflare Container.
Results, Good: The app runs the same on my Mac and online. We can move the image to another host.
Result, bad: The plan costs $5 a month, and we must maintain a small Worker in front.
