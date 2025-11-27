from django.http import JsonResponse
from django.shortcuts import render
from requests import Response

from djangoProject.settings import BASE_DIR


def Test(request):
    return render(request, '33.html')



def id_rest(request, nid):
    print(BASE_DIR)
    return JsonResponse({"code": nid, 'msg': 'success!'})