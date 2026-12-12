from email import policy
from email.parser import BytesParser

# filepath - need to download the email

def extract_email_content(filepath):
    with open(filepath, "rb") as f:
        msg = BytesParser(policy=policy.default).parse(f)

    # Extract subject and body (preferring plain text)
    subject = msg.get('subject', '')
    body = ''
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == 'text/plain':
                body = part.get_content()
                break
    else:
        body = msg.get_content()

    return subject, body


if __name__ == "__main__":
    print(f"--- Subject ---\n{extract_email_content('/home/dustyd-mint/Pictures/test_email.eml')[0]}")
    print(f"--- Body ---\n{extract_email_content('/home/dustyd-mint/Pictures/test_email.eml')[1]}")
