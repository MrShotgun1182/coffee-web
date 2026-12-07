from django.db import transaction

from catalog.models import ProductImageModel
from catalog.repositories import ClearOtherPrimaryImagesRepository


def DeleteUnusedImages(files):
    for storage, name in files:
        if not ProductImageModel.objects.filter(image=name).exists():
            storage.delete(name)


def SaveGallery(product, gallery, written_files):
    previous_files = {image.pk: (image.image.storage, image.image.name) for image in product.images.all()}
    images = gallery.save(commit=False)
    if gallery.primary_image_id is not None:
        ClearOtherPrimaryImagesRepository(product.pk, gallery.primary_image_id)
    obsolete_files = []
    for image in gallery.deleted_objects:
        obsolete_files.append(previous_files[image.pk])
        image.delete()
    uploads = {form.instance.pk: gallery.files.get(form.add_prefix("image")) for form in gallery.forms}
    for image in images:
        upload = uploads.get(image.pk)
        if upload:
            image.image.save(upload.name, upload, save=False)
            written_files.append((image.image.storage, image.image.name))
            if image.pk in previous_files:
                obsolete_files.append(previous_files[image.pk])
        image.save()
    if obsolete_files:
        transaction.on_commit(lambda: DeleteUnusedImages(obsolete_files), robust=True)
