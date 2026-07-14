from django.apps import AppConfig


class HrmsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "hrms"

    def ready(self):
        import os

        if os.environ.get("RUN_MAIN") != "true" and os.environ.get("RENDER"):
            try:
                from django.contrib.auth import get_user_model

                User = get_user_model()

                if not User.objects.filter(username="admin").exists():
                    User.objects.create_superuser(
                        username="admin",
                        email="admin@example.com",
                        password="admin1234",
                    )
                    print("✅ Admin user created")
            except Exception as e:
                print("Admin creation skipped:", e)