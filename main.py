import glob
import imaplib
import json
import os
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


def fetch_eml_files(
        imap_server,
        username,
        password,
        folder="INBOX",
        search_criteria="ALL",
        download_dir="./downloaded_emails/"
):
    """
    Connects to an IMAP server (user input), searches for emails, and saves each
    matching message as a separate .eml file.

    Demo input from test_data.json
    {
        "imap_server": "imap.gmail.com",
        "username": "ckoalman195@gmail.com",
        "password": "dglrzykvaqhngthf",
        "folder": "INBOX",
        "search_criteria": "ALL",
        "download_dir": "./downloaded_emails/"
    }

    """
    os.makedirs(download_dir, exist_ok=True)

    with imaplib.IMAP4_SSL(imap_server) as mail:
        mail.login(username, password)
        mail.select(folder)

        status, data = mail.search(None, search_criteria)
        if status != "OK":
            raise RuntimeError(f"Search failed: {data}")

        email_ids = data[0].split()
        print(f"Found {len(email_ids)} matching emails.")

        for num in email_ids:
            # Request the full raw email in RFC822 format
            status, msg_data = mail.fetch(num, "(RFC822)")
            if status != "OK":
                print(f"Failed to fetch email {num}")
                continue

            # msg_data[0] is a tuple: (header_info, raw_bytes)
            raw_email_bytes = msg_data[0][1]

            # Optional: get UID for a stable filename
            status, uid_data = mail.fetch(num, "UID")
            uid = uid_data[0].decode().split("UID")[1].strip().strip("()")

            filename = os.path.join(download_dir, f"{uid}.eml")
            with open(filename, "wb") as f:
                f.write(raw_email_bytes)

            print(f"Saved {filename}")

    print("Done. Fetched all emails from account's inbox!")


def detect_if_phishing(fetched_email):
    # Phishing filter
    phishing_filter = [
        "spam",
        "luma",
        "phishing",
    ]

    # fetched_email is a tuple: (subject, body)
    # Fallback to empty string if None
    subject = fetched_email[0] or ""
    body = fetched_email[1] or ""

    # Combine subject and body into one big string, and make it all lowercase
    full_text = f"{subject}\n{body}".lower()

    # Keep track of which keywords were found
    found_keywords = []

    for keyword in phishing_filter:
        if keyword.lower() in full_text:
            found_keywords.append(keyword)

    # Check if we found any matches
    return bool(found_keywords), found_keywords


if __name__ == "__main__":

    with open("test_data.json") as file:
        test_json = file.read()

    test_data = json.loads(test_json)


    fetch_eml_files(
        imap_server=test_data["imap_server"],
        username=test_data["username"],
        password=test_data["password"],
        folder=test_data["folder"],
        search_criteria=test_data["search_criteria"],
        download_dir=test_data["download_dir"],
    )

    # uid = input("Enter UID of downloaded email (the file name): ")


    for raw_email in glob.glob(os.path.join(test_data["download_dir"], "*.eml")):

        extracted_email = extract_email_content(raw_email)

        phishing_filter = detect_if_phishing(extracted_email)
        is_phishing, found_keywords = phishing_filter[0], phishing_filter[1]

        if phishing_filter[0]:
            print(f"\n=== {raw_email} ===")
            print(f"--- Subject ---\n{extracted_email[0]}\n")
            print(f"--- Body ---\n{extracted_email[1]}\n")

            print(f"PHISHING DETECTED!\nFound keywords: {found_keywords}")

        else:
            # Don't output anything if no keywords detected
            pass
