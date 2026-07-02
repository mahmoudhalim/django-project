from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core.mail import send_mail
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse_lazy
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.views.generic import FormView, TemplateView
from .forms import RegistrationForm, LoginForm
from .models import User


class TokenGenerator(PasswordResetTokenGenerator):
    pass


account_activation_token = TokenGenerator()


class RegistrationView(FormView):
    template_name = 'accounts/register.html'
    form_class = RegistrationForm
    success_url = reverse_lazy('accounts:activation_sent')

    def form_valid(self, form):
        user = form.save()
        uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
        token = account_activation_token.make_token(user)
        activation_url = self.request.build_absolute_uri(
            reverse_lazy('accounts:activate', kwargs={'uidb64': uidb64, 'token': token})
        )
        send_mail(
            subject='Activate your FundRaise account',
            message=f'Click the link to activate your account: {activation_url}',
            from_email='noreply@fundraise.com',
            recipient_list=[user.email],
            fail_silently=False,
        )
        return super().form_valid(form)


class ActivateView(TemplateView):
    template_name = 'accounts/activation_success.html'

    def get(self, request, uidb64, token):
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = get_object_or_404(User, pk=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return redirect('accounts:activation_invalid')

        if account_activation_token.check_token(user, token):
            user.is_active = True
            user.save()
            return super().get(request)

        return redirect('accounts:activation_invalid')


class ActivationSentView(TemplateView):
    template_name = 'accounts/activation_sent.html'


class ActivationInvalidView(TemplateView):
    template_name = 'accounts/activation_invalid.html'


class LoginView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True
