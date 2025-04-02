from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.template.response import TemplateResponse
from django.contrib import admin


@staff_member_required
def import_db_page(request):
    context = dict(
        admin.site.each_context(request),
    )
    return TemplateResponse(request, "import_db.html", context)


@staff_member_required
def import_db_view(request):
    if request.method == "POST":
        uploaded_file = request.FILES.get("json_file")
        if uploaded_file:
            file_content = uploaded_file.read().decode("utf-8")
            print(file_content)
        return TemplateResponse(
            request,
            "import_db.html",
            {
                "message": "File imported successfully.",
                **admin.site.each_context(request),
            },
        )
    return TemplateResponse(request, "import_db.html", admin.site.each_context(request))
