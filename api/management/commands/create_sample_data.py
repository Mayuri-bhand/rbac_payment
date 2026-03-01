from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from api.models import Payment


class Command(BaseCommand):
    help = 'Create sample users and payments for development/testing'

    def handle(self, *args, **options):
        User = get_user_model()

        users = [
            {'username': 'admin', 'email': 'admin@example.com', 'role': User.ROLE_ADMIN, 'password': 'adminpass'},
            {'username': 'manager', 'email': 'manager@example.com', 'role': User.ROLE_MANAGER, 'password': 'managerpass'},
            {'username': 'alice', 'email': 'alice@example.com', 'role': User.ROLE_CUSTOMER, 'password': 'alicepass'},
        ]

        created = []
        for u in users:
            obj, created_flag = User.objects.get_or_create(username=u['username'], defaults={'email': u['email'], 'role': u['role']})
            if created_flag:
                obj.set_password(u['password'])
                obj.save()
                created.append(obj.username)

        self.stdout.write(self.style.SUCCESS(f"Created users: {', '.join(created) if created else 'none (already exist)'}"))

        # create sample payments for alice
        alice = User.objects.filter(username='alice').first()
        if alice:
            payments_data = [
                {'amount': '19.99', 'currency': 'USD', 'status': Payment.STATUS_PENDING},
                {'amount': '49.50', 'currency': 'USD', 'status': Payment.STATUS_INITIATED},
                {'amount': '5.00', 'currency': 'USD', 'status': Payment.STATUS_COMPLETED},
            ]
            created_payments = []
            for pd in payments_data:
                p = Payment.objects.create(user=alice, amount=pd['amount'], currency=pd['currency'], status=pd['status'])
                if p.status == Payment.STATUS_INITIATED:
                    p.reference = f"REF-{p.id}-{alice.id}"
                    p.save()
                created_payments.append(f"{p.id}:{p.amount}:{p.status}")

            self.stdout.write(self.style.SUCCESS(f"Created payments for alice: {', '.join(created_payments)}"))
        else:
            self.stdout.write(self.style.WARNING('User alice not found; skipping payments creation'))

        self.stdout.write(self.style.SUCCESS('Sample data creation complete.'))
