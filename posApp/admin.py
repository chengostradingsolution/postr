from django.contrib import admin
from posApp.models import CartItem,Category, Products, Sales, salesItems,Customer,Payment,ProformaSales




class CartItemAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'content_type',
        'object_id',
        'customer_id_display',
        'username',
        'name',
        'hsn',
        'code',
        'uom',
        'qty',
        'price',
        'tamount',
        'dispercent',
        'dis',
        'taxamount',
        'sgstpercent',
        'sgst',
        'cgstpercent',
        'cgst',
        'totalamount',
    ]

    def customer_id_display(self, obj):
        return obj.customer.id if obj.customer else None

    customer_id_display.short_description = 'Customer ID'
    # list_filter=['customer','content_type','object_id']

class CustomerAdmin(admin.ModelAdmin):
    list_display=[ 'id','name','gstin','phone','email','city','state','date_added'
]


class SalesAdmin(admin.ModelAdmin):
        list_display=[ 'id','user_id', 'code', 'customer','transportmode', 'grand_total' ,'date_added' ,'date_updated'] 




class ProformaAdmin(admin.ModelAdmin):
    list_display=[ 'id','user_id' ,'code' ,'customer' ,'tqty','sub_total' ,'tax_amount' ,'total_discounts' ,'tcgst' ,'tsgst' ,'tigst' ,'ttax' ,'taxable' ,'grand_total' ,'status' 
    ]
    list_filter=['customer','code']



class PaymentAdmin(admin.ModelAdmin):
        list_display=[ 'id',
    
  'customer',
    'voucher_no' ,
    'payment_type' ,
    'amount' ,
    'reference_no' ,
    'bank_name' ,
    'cheque_no' ,
    'cheque_date' ,
    'narration' ,
    
    'date_added' ,
    'date_updated'    ] 
    



# Register your models here.
admin.site.register(Category)
admin.site.register(Products)
admin.site.register(Sales,SalesAdmin)
admin.site.register(ProformaSales,ProformaAdmin)


admin.site.register(salesItems)
admin.site.register(CartItem,CartItemAdmin)
admin.site.register(Customer,CustomerAdmin)
admin.site.register(Payment,PaymentAdmin)

# admin.site.register(Employees)
