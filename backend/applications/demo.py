"""Sample data for demo accounts: the seed_demo command and the "Try the demo" button."""

import secrets
from datetime import timedelta

from django.contrib.auth.hashers import UNUSABLE_PASSWORD_PREFIX
from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone

from applications.models import Application
from inbox.models import InboundEmail, Inbox

GUEST_PREFIX = "demo-"
GUEST_LIFETIME = timedelta(days=1)
MAX_GUESTS = 200

S = Application.Status

# company, position, status, days ago, salary, currency, notes
APPLICATIONS = [
    (
        "Caspian Digital",
        "Backend Developer (Python)",
        S.INTERVIEW,
        3,
        2800,
        "AZN",
        "Second round with the team lead on Thursday.",
    ),
    ("Absheron Payments", "Django Developer", S.APPLIED, 5, 3200, "AZN", ""),
    (
        "Khazar Logistics",
        "Full-stack Developer",
        S.OFFER,
        21,
        2500,
        "USD",
        "Offer until the end of the month, asked for remote Fridays.",
    ),
    (
        "Baku Cloud Lab",
        "Junior DevOps Engineer",
        S.REJECTED,
        30,
        None,
        "AZN",
        "They chose someone with more Kubernetes experience.",
    ),
    ("Ganja AgroTech", "Python Developer", S.APPLIED, 8, 2000, "AZN", ""),
    (
        "Shirvan Retail",
        "Data Analyst",
        S.WISHLIST,
        1,
        None,
        "AZN",
        "Looks interesting, update the CV with the SQL project first.",
    ),
    (
        "Northwind Analytics",
        "Backend Engineer",
        S.INTERVIEW,
        12,
        3000,
        "USD",
        "Take-home task: small REST API with tests.",
    ),
    ("Lankaran Health", "Software Engineer", S.APPLIED, 15, 2400, "AZN", ""),
    ("Sumgait Energy", "Internal Tools Developer", S.REJECTED, 40, 1800, "AZN", ""),
    ("Qabala Travel", "React Developer", S.WISHLIST, 2, 2200, "AZN", ""),
    (
        "Contoso Bank",
        "Junior Backend Developer",
        S.APPLIED,
        10,
        None,
        "AZN",
        "Referral from a former classmate.",
    ),
    ("Mingachevir Media", "Web Developer", S.REJECTED, 25, 1500, "AZN", ""),
]

# company, subject, sender, outcome, status, previous status
EMAILS = [
    (
        "Caspian Digital",
        "Interview invitation: Backend Developer (Python)",
        "Caspian Digital HR <hr@caspian-digital.example>",
        InboundEmail.Outcome.UPDATED,
        S.INTERVIEW,
        S.APPLIED,
    ),
    (
        "Absheron Payments",
        "Thank you for applying to Absheron Payments",
        "Absheron Payments <jobs@absheron-payments.example>",
        InboundEmail.Outcome.CREATED,
        S.APPLIED,
        "",
    ),
    (
        "Baku Cloud Lab",
        "Your application for Junior DevOps Engineer",
        "Baku Cloud Lab <careers@bakucloudlab.example>",
        InboundEmail.Outcome.UPDATED,
        S.REJECTED,
        S.APPLIED,
    ),
    (
        "Azure Coast Studio",
        "Offer letter: Frontend Developer",
        "Azure Coast Studio <people@azurecoast.example>",
        InboundEmail.Outcome.PENDING,
        S.OFFER,
        "",
    ),
]


def fill_demo(user):
    """Replace everything the user has with the sample data."""
    user.applications.all().delete()
    user.inbound_emails.all().delete()
    Inbox.objects.get_or_create(user=user)

    today = timezone.localdate()
    by_company = {}
    for company, position, status, days_ago, salary, currency, notes in APPLICATIONS:
        by_company[company] = Application.objects.create(
            user=user,
            company=company,
            position=position,
            status=status,
            applied_on=today - timedelta(days=days_ago),
            salary=salary,
            currency=currency,
            notes=notes,
        )

    for company, subject, sender, outcome, status, previous in EMAILS:
        application = by_company.get(company)
        InboundEmail.objects.create(
            user=user,
            application=application,
            sender=sender,
            subject=subject,
            status=status,
            company=company,
            position=application.position if application else "Frontend Developer",
            outcome=outcome,
            previous_status=previous,
        )


def guests():
    # Nobody can sign up without a password, so a real "demo-..." user is never matched.
    return User.objects.filter(
        username__startswith=GUEST_PREFIX, password__startswith=UNUSABLE_PASSWORD_PREFIX
    )


@transaction.atomic
def create_guest():
    """A new account with sample data, or None when too many are in use. Old ones are removed."""
    guests().filter(date_joined__lt=timezone.now() - GUEST_LIFETIME).delete()
    if guests().count() >= MAX_GUESTS:
        return None
    user = User.objects.create_user(username=GUEST_PREFIX + secrets.token_hex(4))
    fill_demo(user)
    return user
