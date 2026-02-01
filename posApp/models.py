from datetime import datetime
from unicodedata import category
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericRelation

# Create your models here.

# class Employees(models.Model):
#     code = models.CharField(max_length=100,blank=True)
#     firstname = models.TextField()
#     middlename = models.TextField(blank=True,null= True)
#     lastname = models.TextField()
#     gender = models.TextField(blank=True,null= True)
#     dob = models.DateField(blank=True,null= True)
#     contact = models.TextField()
#     address = models.TextField()
#     email = models.TextField()
#     department_id = models.ForeignKey(Department, on_delete=models.CASCADE)
#     position_id = models.ForeignKey(Position, on_delete=models.CASCADE)
#     date_hired = models.DateField()
#     salary = models.FloatField(default=0)
#     status = models.IntegerField()
#     date_added = models.DateTimeField(default=timezone.now)
#     date_updated = models.DateTimeField(auto_now=True)

    # def __str__(self):
    #     return self.firstname + ' ' +self.middlename + ' '+self.lastname + ' '
class Category(models.Model):
    name = models.TextField()
    description = models.TextField()
    status = models.IntegerField(default=1)
    date_added = models.DateTimeField(default=timezone.now)
    date_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Products(models.Model):
    code = models.CharField(max_length=100)
    hsn = models.CharField(max_length=100)

    uom=models.CharField(max_length=100)
    category_id = models.ForeignKey(Category, on_delete=models.CASCADE)
    name = models.TextField()
    description = models.TextField()
    price = models.FloatField(default=0)
    status = models.IntegerField(default=1)
    date_added = models.DateTimeField(default=timezone.now)
    date_updated = models.DateTimeField(auto_now=True)
    sgst=models.FloatField(default=0)
    cgst=models.FloatField(default=0)
    igst=models.FloatField(default=0)


    dispercent=models.FloatField(default=0)
    stockq=models.IntegerField(default=0)
    PRODUCT_TYPE = (
    ('GOODS', 'Goods'),
    ('SERVICE', 'Service'),
)

    product_type = models.CharField(
        max_length=10,
        choices=PRODUCT_TYPE,
        default='GOODS'
    )



    def __str__(self):
        return self.code + " - " + self.name



class Customer(models.Model):
    # code = models.CharField(max_length=100,blank=True)
    name = models.TextField()
    phone = models.TextField()
    address = models.TextField()
    city = models.CharField(max_length=100)

    state = models.CharField(max_length=100)
    pin = models.IntegerField()
    statecode = models.IntegerField()
    email = models.TextField()
    gstin = models.CharField(max_length=100)

    sname = models.TextField()
    sphone = models.TextField()
    saddress = models.TextField(blank=True)
    scity = models.CharField(max_length=100)
    sstate = models.CharField(max_length=100)
    spin = models.IntegerField(null=True, blank=True)
    sstatecode = models.IntegerField(null=True, blank=True)
    semail = models.TextField()
    sgstin = models.CharField(max_length=100)
    status = models.IntegerField()
    date_added = models.DateTimeField(default=timezone.now)
    date_updated = models.DateTimeField(auto_now=True)













class Sales(models.Model):
    user_id=models.ForeignKey(User, on_delete=models.CASCADE)
    tqty=models.IntegerField(default=0)
    code = models.CharField(max_length=100)
    # customer_old=models.CharField(max_length=100,null=True)
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True)
    cart_items = GenericRelation(
        'CartItem',
        content_type_field='content_type',
        object_id_field='object_id',
        related_query_name='sales'
    )

   
    transportmode = models.CharField(max_length=100, null=True, blank=True)
    vehiclenumber = models.CharField(max_length=100, null=True, blank=True)
    placeofsupply = models.CharField(max_length=100, null=True, blank=True)
    paymentterms = models.CharField(max_length=100, null=True, blank=True)



    sub_total = models.FloatField(default=0)
    grand_total = models.FloatField(default=0)
    tax_amount = models.FloatField(default=0)
    total_discounts = models.FloatField(default=0)
    tcgst=models.FloatField(default=0)
    tsgst=models.FloatField(default=0)
    tigst=models.FloatField(default=0)

    ttax=models.FloatField(default=0)
    taxable=models.FloatField(default=0)



    date_added = models.DateTimeField(default=timezone.now)
    date_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.code




class salesItems(models.Model):
    sale_id = models.ForeignKey(Sales,on_delete=models.CASCADE)
    product_id = models.ForeignKey(Products,on_delete=models.CASCADE)
    price = models.FloatField(default=0)
    qty = models.FloatField(default=0)
    total = models.FloatField(default=0)

class ProformaSales(models.Model):
    user_id = models.ForeignKey(User, on_delete=models.CASCADE)
    code = models.CharField(max_length=100, unique=True)

    # customer_old = models.CharField(max_length=100, null=True)
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True)
   
    cart_items = GenericRelation(
        'CartItem',
        content_type_field='content_type',
        object_id_field='object_id',
        related_query_name='proforma'
    )




    
    
    transportmode = models.CharField(max_length=100, null=True, blank=True)
    vehiclenumber = models.CharField(max_length=100, null=True, blank=True)
    placeofsupply = models.CharField(max_length=100, null=True, blank=True)
    paymentterms = models.CharField(max_length=100, null=True, blank=True)


    tqty = models.IntegerField(default=0)
    sub_total = models.FloatField(default=0)
    tax_amount = models.FloatField(default=0)
    total_discounts = models.FloatField(default=0)

    tcgst = models.FloatField(default=0)
    tsgst = models.FloatField(default=0)
    tigst = models.FloatField(default=0)

    ttax = models.FloatField(default=0)
    taxable = models.FloatField(default=0)

    grand_total = models.FloatField(default=0)

    STATUS = (
        ('DRAFT', 'Draft'),
        ('APPROVED', 'Approved'),
        ('CONVERTED', 'Converted to Invoice'),
        ('CANCELLED', 'Cancelled'),
    )
    status = models.CharField(max_length=20, choices=STATUS, default='DRAFT')

    converted_sale = models.OneToOneField(
        Sales,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    date_added = models.DateTimeField(default=timezone.now)
    date_updated = models.DateTimeField(auto_now=True)
    def get_document_to_display(self):
        """
        Returns the document to display (proforma or converted invoice)
        """
        if self.status == 'CONVERTED' and self.converted_sale:
            return {
                'type': 'invoice',
                'object': self.converted_sale,
                'url_name': 'invoicepage',
                'code': self.converted_sale.code
            }
        else:
            return {
                'type': 'proforma',
                'object': self,
                'url_name': 'proforma_invoice',
                'code': self.code
            }

    def __str__(self):
        return f"PROFORMA-{self.code}"


# class Receipt(models.Model):
#     sale_id = models.ForeignKey(Sales,on_delete=models.CASCADE)

class CartItem(models.Model):
    username=models.CharField(max_length=100)
    # sale_old = models.CharField(max_length=100,null=True, blank=True)
    # sale = models.ForeignKey(Sales, on_delete=models.CASCADE, null=True)
    
    #generic foreign key
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE,null=True, blank=True)
    object_id = models.PositiveIntegerField(null=True, blank=True)
    sale_object = GenericForeignKey('content_type', 'object_id')

    product_type = models.CharField(
        max_length=10,
        default='Goods'
    )

    # customer_old=models.CharField(max_length=100,blank=True)
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True)

    name = models.TextField()
    code = models.CharField(max_length=100)
    hsn = models.CharField(max_length=100,null=True)


    uom=models.CharField(max_length=100,blank=True)
    qty = models.FloatField(default=0)


    price = models.FloatField(default=0)
    tamount = models.FloatField(default=0)
    dispercent=models.FloatField(default=0)
    dis=models.FloatField(default=0)

    taxamount = models.FloatField(default=0)

    sgstpercent=models.FloatField(default=0)

    sgst=models.FloatField(default=0)

    cgstpercent=models.FloatField(default=0)

    cgst=models.FloatField(default=0)

    igstpercent=models.FloatField(default=0)

    igst=models.FloatField(default=0)


    totalamount = models.FloatField(default=0)
    # date_added = models.DateTimeField(default=timezone.now)
    # date_updated = models.DateTimeField(auto_now=True)




class Payment(models.Model):
    PAYMENT_TYPES = [
        ('CASH', 'Cash'),
        ('CHEQUE', 'Cheque'),
        ('UPI', 'UPI'),

        ('ONLINE', 'Online Transfer'),
        ('RTGS', 'RTGS'),
        ('NEFT', 'NEFT'),
        ('CREDIT_CARD', 'Credit Card'),
        ('OTHER', 'Other'),
    ]
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='payments')
    date = models.DateField()
    voucher_no = models.CharField(max_length=100, unique=True)
    payment_type = models.CharField(max_length=20, choices=PAYMENT_TYPES, default='CASH')
    amount = models.FloatField()
    reference_no = models.CharField(max_length=100, blank=True, null=True)
    bank_name = models.CharField(max_length=100, blank=True, null=True)
    cheque_no = models.CharField(max_length=100, blank=True, null=True)
    cheque_date = models.DateField(blank=True, null=True)
    narration = models.TextField(blank=True, null=True)
    
    date_added = models.DateTimeField(default=timezone.now)
    date_updated = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"PYT-{self.voucher_no} - {self.customer.name} - ₹{self.amount}"
    
    class Meta:
        ordering = ['-date', '-id']