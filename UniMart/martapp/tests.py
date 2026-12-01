from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse
from allauth.socialaccount.models import SocialAccount

from .models import Profile


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
)
class ProfileAndAvatarTests(TestCase):
    def test_profile_created_automatically_on_user_creation(self):
        user = User.objects.create_user(username="googleuser", email="g@example.com", password="pw")
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_profile_and_edit_profile_create_missing_profile(self):
        user = User.objects.create_user(username="legacyuser", email="legacy@example.com", password="pw")
        Profile.objects.filter(user=user).delete()
        self.assertFalse(Profile.objects.filter(user=user).exists())

        self.client.force_login(user)

        resp = self.client.get(reverse("profile"))
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(Profile.objects.filter(user=user).exists())

        Profile.objects.filter(user=user).delete()
        resp_edit = self.client.get(reverse("edit_profile"))
        self.assertEqual(resp_edit.status_code, 200)
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_google_avatar_shown_in_navbar_and_profile(self):
        user = User.objects.create_user(
            username="guser",
            email="guser@example.com",
            first_name="Badhon",
            password="pw",
        )
        SocialAccount.objects.create(
            user=user,
            provider="google",
            uid="123456",
            extra_data={"picture": "https://lh3.googleusercontent.com/a/test-avatar"},
        )
        self.client.force_login(user)

        home_resp = self.client.get(reverse("home"))
        self.assertEqual(home_resp.status_code, 200)
        self.assertContains(home_resp, "https://lh3.googleusercontent.com/a/test-avatar")
        self.assertNotContains(home_resp, 'src="#"')

        profile_resp = self.client.get(reverse("profile"))
        self.assertEqual(profile_resp.status_code, 200)
        self.assertContains(profile_resp, "https://lh3.googleusercontent.com/a/test-avatar")

    def test_register_does_not_fail_with_profile_signal(self):
        resp = self.client.post(
            reverse("register"),
            {
                "first_name": "Test",
                "last_name": "User",
                "username": "testreg",
                "email": "testreg@example.com",
                "password1": "strongpass123",
                "password2": "strongpass123",
                "is_active": "on",
            },
        )
        self.assertEqual(resp.status_code, 302)
        user = User.objects.get(username="testreg")
        self.assertTrue(Profile.objects.filter(user=user).exists())
