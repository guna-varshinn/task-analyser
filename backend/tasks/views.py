from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import AnalyzeSerializer, TaskSerializer
from .scoring import compute_scores

class AnalyzeView(APIView):
    def post(self, request):
        serializer = AnalyzeSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({'error': 'Invalid payload', 'details': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        data = serializer.validated_data
        tasks = data['tasks']
        strategy = data.get('strategy', 'smart')
        results, meta = compute_scores([t for t in tasks], strategy)
        return Response({'tasks': results, 'meta': meta})

class SuggestView(APIView):
    def get(self, request):
        import json
        tasks_json = request.query_params.get('tasks')
        strategy = request.query_params.get('strategy','smart')
        if tasks_json:
            try:
                tasks = json.loads(tasks_json)
            except Exception:
                return Response({'error': 'Invalid tasks JSON in query param'}, status=400)
        else:
            return Response({'error': 'Provide tasks JSON in query param: ?tasks='}, status=400)
        results, meta = compute_scores(tasks, strategy)
        top3 = results[:3]
        return Response({'suggestions': top3, 'meta': meta})
