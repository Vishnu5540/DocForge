# Streamlit Community Cloud checklist

No deployment is authorized. Wait for clean security, licensing, correctness and capacity reviews, explicit owner approval and an approved branch.

1. In the browser, open [Community Cloud](https://share.streamlit.io/) with the approved GitHub account. Confirm the free service and applicable terms. Stop if payment or new permissions are required.
2. Choose Create app, select Vishnu5540/DocForge, the approved revision's branch and app.py at repository root. In Advanced settings select Python 3.12. Use the free subdomain and no app secrets. Verify the Linux requirements.txt lock is installed. See [deployment settings](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).
3. Following explicit launch approval, check startup, then test each workflow with synthetic samples only. Reopen downloads and verify values, counts, status and source columns. Confirm reset and session isolation in two browser profiles. Verify busy handling, expiry, cold starts and peak memory at the actual host limits.
4. Record the observed URL, revision, latency, memory, output size and limits in STATUS.md. If checks fail, stop serving the app and restore the last approved revision or leave it offline. Shared resources and hibernation affect availability. Reduce quotas instead of upgrading.
