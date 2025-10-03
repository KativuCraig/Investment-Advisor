from django.urls import path
from .views import RegisterView, UserDetailView, CustomTokenObtainPairView, InvestmentAdviceView, BusinessAdviceView, AskAdviceView, OnboardingView, DynamicQuestionsView, ClientDashboardView, ScenarioSimulationView, GenerateReportView, ReportSummaryView, UserOnboardingStatusView, UserOnboardingDataView, MarketDataView
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework.schemas import get_schema_view

urlpatterns = [
    path('token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('register/', RegisterView.as_view(), name='register'),
    path('user-details/', UserDetailView.as_view(), name='user-details'),
    path('user-onboarding-status/', UserOnboardingStatusView.as_view(), name='user-onboarding-status'),
    path('user-onboarding-data/<int:onboarding_id>/', UserOnboardingDataView.as_view(), name='user-onboarding-data'),
    path('market-data/', MarketDataView.as_view(), name='market-data'),
    path('investment-advice/', InvestmentAdviceView.as_view(), name='investment-advice'),
    path('business-advice/', BusinessAdviceView.as_view(), name='business-advice'),
    path('ask-advice/', AskAdviceView.as_view(), name='ask-advice'),
    path('onboarding/', OnboardingView.as_view(), name='onboarding'),
    path('dynamic-questions/', DynamicQuestionsView.as_view(), name='dynamic-questions'),
    path('dashboard/<int:onboarding_id>/', ClientDashboardView.as_view(), name='client-dashboard'),
    path('scenario-simulation/', ScenarioSimulationView.as_view(), name='scenario-simulation'),
    path('generate-report/<int:onboarding_id>/', GenerateReportView.as_view(), name='generate-report'),
    path('generate-report/', GenerateReportView.as_view(), name='generate-custom-report'),
    path('report-summary/<int:onboarding_id>/', ReportSummaryView.as_view(), name='report-summary'),
    path("schema/", get_schema_view(title="API Schema", description="Auto generated schema", version="1.0.0"), name="openapi-schema"),
]
