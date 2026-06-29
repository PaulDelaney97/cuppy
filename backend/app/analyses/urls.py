from django.urls import path

from app.analyses.views import AnalysisCollectionView, AnalysisDetailView

urlpatterns = [
	path("analyses", AnalysisCollectionView.as_view(), name="analysis-collection"),
	path("analyses/<uuid:analysis_id>", AnalysisDetailView.as_view(), name="analysis-detail"),
]
