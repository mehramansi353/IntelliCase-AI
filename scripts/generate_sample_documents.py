
from pathlib import Path
from textwrap import dedent
from xml.sax.saxutils import escape

from docx import Document
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

from config.settings import settings
from utils.logger import get_logger


logger = get_logger(__name__)

DATA_DIRECTORY = settings.INPUT_DIRECTORY


SAMPLE_DOCUMENTS = [

    (
        "complaint_001.txt",
        """
        Customer Name: Rahul Sharma
        Email: rahul@example.com
        Phone: 0000000001
        Product: Broadband Internet Service

        Complaint:
        Frequent internet disconnections for the past
        five days.

        Action Taken:
        The router was restarted remotely, but the
        issue remains unresolved.

        Escalation:
        Forwarded to the network engineering team.

        Supporting Document: Not available.
        Case Status: Escalated
        """
    ),

    (
        "complaint_002.pdf",
        """
        Customer Name: Priya Verma
        Email: priya@example.com
        Phone: 0000000002
        Product: Mobile Postpaid Service

        Complaint:
        The customer was incorrectly charged twice
        for the monthly subscription.

        Action Taken:
        The duplicate charge was reversed and the
        corrected invoice was issued.

        Escalation: Not required.
        Supporting Document: Invoice available.
        Case Status: Resolved
        """
    ),

    (
        "complaint_003.docx",
        """
        Customer Name: Amit Gupta
        Email: amit@example.com
        Phone: 0000000003
        Product: Online Electronics Order

        Complaint:
        The laptop ordered by the customer has not
        been delivered by the promised date.

        Action Taken:
        The logistics team has been contacted.
        Delivery confirmation is awaited.

        Escalation: Not required at present.
        Supporting Document: Order receipt available.
        Case Status: Open
        """
    ),

    (
        "complaint_004.pdf",
        """
        Customer Name: Neha Singh
        Email: neha@example.com
        Phone: 0000000004
        Product: Home Appliance

        Complaint:
        The customer received a damaged microwave.

        Action Taken:
        A replacement request has been registered.
        Pickup has not yet been scheduled.

        Escalation: Not required.
        Supporting Document: Damage photographs available.
        Case Status: Open
        """
    ),

    (
        "complaint_005.txt",
        """
        Customer Name: Karan Mehta
        Email: karan@example.com
        Phone: 0000000005
        Product: Online Shopping Service

        Complaint:
        The customer has not received the refund
        for a cancelled order.

        Action Taken:
        The refund request is being reviewed by
        the finance team.

        Escalation: Not required at present.
        Supporting Document: Cancellation receipt available.
        Case Status: Pending
        """
    ),

    (
        "complaint_006.docx",
        """
        Customer Name: Sneha Kapoor
        Email: sneha@example.com
        Phone: 0000000006
        Product: Customer Support Service

        Complaint:
        The customer reported inappropriate behavior
        by a support representative.

        Action Taken:
        The interaction has been referred to the
        customer experience manager for review.

        Escalation: Required.
        Supporting Document: Call recording available.
        Case Status: Escalated
        """
    ),

    (
        "complaint_007.pdf",
        """
        Customer Name: Vikram Malhotra
        Email: vikram@example.com
        Phone: 0000000007
        Product: Digital Payment Service

        Complaint:
        The customer reported an unauthorized
        transaction of INR 8500.

        Action Taken:
        The payment account has been temporarily
        restricted and the fraud team notified.

        Escalation: Required.
        Supporting Document: Transaction statement available.
        Case Status: Escalated
        """
    ),

    (
        "complaint_008.txt",
        """
        Customer Name: Anjali Rao
        Product: Software Subscription

        Complaint:
        The customer cannot access the subscription
        after completing payment.

        Action Taken:
        The support team is investigating the issue.

        Escalation: Not required at present.
        Supporting Document: Not available.
        Case Status: Open

        Customer email and phone were not provided.
        """
    ),

    (
        "complaint_009.docx",
        """
        Customer Name: Rohan Das
        Email: rohan@example.com
        Phone: 0000000009
        Product: Premium Membership

        Inquiry:
        The customer requested information about
        the benefits of upgrading to a premium plan.

        Action Taken:
        Membership details were provided.

        No complaint was raised.
        Escalation: Not required.
        Supporting Document: Not available.
        Case Status: Closed
        """
    ),

    (
        "complaint_010.pdf",
        """
        Customer Name: Pooja Jain
        Email: pooja@example.com
        Phone: 0000000010
        Product: Business Software

        Complaint:
        The customer was unable to activate the
        purchased software license.

        Action Taken:
        The license was reissued and successful
        activation was confirmed by the customer.

        Escalation: Not required.
        Supporting Document: Purchase invoice available.
        Case Status: Resolved
        """
    )
]


def create_txt(file_path: Path, content: str) -> None:
    file_path.write_text(
        content,
        encoding="utf-8"
    )


def create_docx(file_path: Path, content: str) -> None:

    document = Document()

    document.add_heading(
        "Customer Case Report",
        level=1
    )

    for paragraph in content.split("\n\n"):
        document.add_paragraph(paragraph)

    document.save(str(file_path))


def create_pdf(file_path: Path, content: str) -> None:

    styles = getSampleStyleSheet()

    pdf = SimpleDocTemplate(
        str(file_path),
        pagesize=A4
    )

    elements = [
        Paragraph(
            "Customer Case Report",
            styles["Title"]
        ),
        Spacer(1, 12)
    ]

    for paragraph in content.split("\n\n"):

        safe_text = escape(paragraph).replace(
            "\n", "<br/>"
        )

        elements.append(
            Paragraph(
                safe_text,
                styles["BodyText"]
            )
        )

        elements.append(Spacer(1, 10))

    pdf.build(elements)


def generate_sample_documents() -> None:

    DATA_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True
    )

    generators = {
        ".txt": create_txt,
        ".docx": create_docx,
        ".pdf": create_pdf
    }

    generated_count = 0

    for filename, raw_content in SAMPLE_DOCUMENTS:

        file_path = DATA_DIRECTORY / filename

        if file_path.exists():
            logger.warning(
                "File already exists, skipping: %s",
                filename
            )
            continue

        content = dedent(raw_content).strip()

        generator = generators[file_path.suffix]

        generator(file_path, content)

        generated_count += 1

        logger.info(
            "Generated sample document: %s",
            filename
        )

    logger.info(
        "Sample document generation completed. "
        "New documents created: %d",
        generated_count
    )


if __name__ == "__main__":
    generate_sample_documents()
