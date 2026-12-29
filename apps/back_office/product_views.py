from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect
from django.utils.translation import override
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from catalog.actions import SaveProductAction
from catalog.models import ProductModel
from catalog.repositories import LockCategoryHierarchyRepository

from .comparisons import save_choice
from .product_gallery import DeleteUnusedImages, SaveGallery
from .product_forms import ProductFilterForm, StaffGalleryFormSet, StaffProductForm
from .selectors import ListStaffProducts
from .staff import RenderStaffPage, active_staff_required


@never_cache
@active_staff_required
@require_safe
def ProductsView(request):
    with override("fa"):
        filters = ProductFilterForm(request.GET)
        products = ProductModel.objects.none()
        if filters.is_valid():
            category = filters.cleaned_data["category"]
            products = ListStaffProducts(filters.cleaned_data["q"], category.pk if category else None)
        return RenderStaffPage(request, "back_office/products.html", "products", {
            "filters": filters, "products": products,
        })


@never_cache
@active_staff_required
@require_http_methods(["GET", "HEAD", "POST"])
def ProductFormView(request, product_id=None):
    with override("fa"):
        if request.method == "POST":
            written_files = []
            try:
                with transaction.atomic():
                    # Catalog admin uses this lock as well. Validate the latest gallery under it.
                    LockCategoryHierarchyRepository()
                    product = get_object_or_404(ProductModel, pk=product_id) if product_id else ProductModel()
                    form = StaffProductForm(request.POST, instance=product)
                    gallery = StaffGalleryFormSet(request.POST, request.FILES, instance=product)
                    product_valid = form.is_valid()
                    gallery_valid = gallery.is_valid()
                    if product_valid and gallery_valid:
                        SaveProductAction(form.save(commit=False))
                        save_choice(form)
                        SaveGallery(product, gallery, written_files)
                if product_valid and gallery_valid:
                    return redirect("back_office:products")
            except ValidationError as error:
                DeleteUnusedImages(written_files)
                if error.code != "category_not_leaf":
                    raise
                form.add_error("category", "یک زیردسته انتخاب کنید.")
            except IntegrityError:
                DeleteUnusedImages(written_files)
                if not ProductModel.objects.filter(sku=product.sku).exclude(pk=product.pk).exists():
                    raise
                form.add_error("sku", "محصولی با این کد کالا وجود دارد.")
            except Exception:
                DeleteUnusedImages(written_files)
                raise
        else:
            product = get_object_or_404(ProductModel, pk=product_id) if product_id else ProductModel()
            initial = {} if product_id else {"category": request.GET.get("category")}
            form = StaffProductForm(instance=product, initial=initial)
            gallery = StaffGalleryFormSet(instance=product)

        return RenderStaffPage(request, "back_office/product_form.html", "products", {
            "form": form, "gallery": gallery, "editing": product_id is not None,
        })
