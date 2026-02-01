from pickle import FALSE
from django.shortcuts import redirect, render
from django.http import HttpResponse,JsonResponse
from flask import jsonify
from posApp.models import Category, Products, Sales, salesItems,CartItem,Customer,ProformaSales,Payment
from django.db.models import Count, Sum
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
import json, sys
import datetime
from twilio.rest import Client
from .utils import amount_in_words,generate_invoice_number,generate_proforma_number


from datetime import date, datetime

# Login
def login_user(request):
    logout(request)
    resp = {"status":'failed','msg':''}
    username = ''
    password = ''
    if request.POST:
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(username=username, password=password)
        if user is not None:
            if user.is_active:
                login(request, user)
                resp['status']='success'
            else:
                resp['msg'] = "Incorrect username or password"
        else:
            resp['msg'] = "Incorrect username or password"
    return HttpResponse(json.dumps(resp),content_type='application/json')

#Logout
def logoutuser(request):
    logout(request)
    return redirect('/')

# Create your views here.
@login_required
def home(request):
    now = datetime.now()
    current_year = now.strftime("%Y")
    current_month = now.strftime("%m")
    current_day = now.strftime("%d")
    categories = len(Category.objects.all())
    products = len(Products.objects.all())
    transaction = len(Sales.objects.filter(
        date_added__year=current_year,
        date_added__month = current_month,
        date_added__day = current_day
    ))
    today_sales = Sales.objects.filter(
        date_added__year=current_year,
        date_added__month = current_month,
        date_added__day = current_day
    ).all()
    total_sales = sum(today_sales.values_list('grand_total',flat=True))
    tot_sales = Sales.objects.all()
    total_sales_tillnow = sum(tot_sales.values_list('grand_total',flat=True))
    print(total_sales_tillnow)
    context = {
        'page_title':'Home',
        'categories' : categories,
        'products' : products,
        'transaction' : transaction,
        'total_sales' : total_sales,
        'total_sales_tillnow' : total_sales_tillnow,

    }
    return render(request, 'posApp/home.html',context)


def about(request):
    context = {
        'page_title':'About',
    }
    return render(request, 'posApp/about.html',context)

#Categories
@login_required
def category(request):
    category_list = Category.objects.all()
    # category_list = {}
    context = {
        'page_title':'Category List',
        'category':category_list,
    }
    return render(request, 'posApp/category.html',context)
@login_required
def manage_category(request):
    category = {}
    if request.method == 'GET':
        data =  request.GET
        id = ''
        if 'id' in data:
            id= data['id']
        if id.isnumeric() and int(id) > 0:
            category = Category.objects.filter(id=id).first()

    context = {
        'category' : category
    }
    return render(request, 'posApp/manage_category.html',context)

@login_required
def save_category(request):
    data =  request.POST
    resp = {'status':'failed'}
    try:
        if (data['id']).isnumeric() and int(data['id']) > 0 :
            save_category = Category.objects.filter(id = data['id']).update(name=data['name'], description = data['description'],status = data['status'])
        else:
            save_category = Category(name=data['name'], description = data['description'],status = data['status'])
            save_category.save()
        resp['status'] = 'success'
        messages.success(request, 'Category Successfully saved.')
    except:
        resp['status'] = 'failed'
    return HttpResponse(json.dumps(resp), content_type="application/json")

@login_required
def delete_category(request):
    data =  request.POST
    resp = {'status':''}
    try:
        Category.objects.filter(id = data['id']).delete()
        resp['status'] = 'success'
        messages.success(request, 'Category Successfully deleted.')
    except:
        resp['status'] = 'failed'
    return HttpResponse(json.dumps(resp), content_type="application/json")

# Products
@login_required
def products(request):
    product_list = Products.objects.all()
    context = {
        'page_title':'Product List',
        'products':product_list,
    }
    return render(request, 'posApp/products.html',context)
@login_required
def manage_products(request):
    product = {}
    categories = Category.objects.filter(status = 1).all()
    if request.method == 'GET':
        data =  request.GET
        id = ''
        if 'id' in data:
            id= data['id']
        if id.isnumeric() and int(id) > 0:
            product = Products.objects.filter(id=id).first()

    context = {
        'product' : product,
        'categories' : categories
    }
    return render(request, 'posApp/manage_product.html',context)

@login_required
def save_product(request):
    data =  request.POST
    resp = {'status':'failed'}
    id= ''
    if 'id' in data:
        id = data['id']
    if id.isnumeric() and int(id) > 0:
        check = Products.objects.exclude(id=id).filter(code=data['code']).all()
    else:
        check = Products.objects.filter(code=data['code']).all()
    if len(check) > 0 :
        resp['msg'] = "Product Code Already Exists in the database"
    else:
        category = Category.objects.filter(id = data['category_id']).first()
        try:
            if (data['id']).isnumeric() and int(data['id']) > 0 :
                save_product = Products.objects.filter(id = data['id']).update(code=data['code'],hsn=data['hsn'],product_type=data['product_type'], category_id=category, name=data['name'], description = data['description'], price = float(data['price']),status = data['status'],uom = data['uom'],cgst = data['cgst'],sgst = data['sgst'],igst = data['igst'],stockq = data['stockq'])
            else:
                save_product = Products(code=data['code'],hsn=data['hsn'],product_type=data['product_type'], category_id=category, name=data['name'], description = data['description'], price = float(data['price']),status = data['status'],uom = data['uom'],cgst = data['cgst'],sgst = data['sgst'],igst = data['igst'],stockq = data['stockq'])
                save_product.save()
            resp['status'] = 'success'
            messages.success(request, 'Product Successfully saved.')
        except:
            resp['status'] = 'failed'
    return HttpResponse(json.dumps(resp), content_type="application/json")

@login_required
def delete_product(request):
    data =  request.POST
    resp = {'status':''}
    try:
        Products.objects.filter(id = data['id']).delete()
        resp['status'] = 'success'
        messages.success(request, 'Product Successfully deleted.')
    except:
        resp['status'] = 'failed'
    return HttpResponse(json.dumps(resp), content_type="application/json")


# Customers
@login_required
def customers(request):
    customer_list = Customer.objects.all()
    context = {
        'page_title':'Customer List',
        'customers':customer_list,
    }
    return render(request, 'posApp/customers.html',context)

@login_required
def manage_customers(request):
    customer = {}
    categories = Category.objects.filter(status = 1).all()
    if request.method == 'GET':
        data =  request.GET
        id = ''
        if 'id' in data:
            id= data['id']
        if id.isnumeric() and int(id) > 0:
            customer = Customer.objects.filter(id=id).first()

    context = {
        'customer' : customer,
        'categories' : categories
    }
    return render(request, 'posApp/manage_customer.html',context)

# @login_required
# def save_customer(request):
#     data =  request.POST
#     resp = {'status':'failed'}
#     id= ''
#     if 'id' in data:
#         id = data['id']
#     if id.isnumeric() and int(id) > 0:
#         check = Customer.objects.exclude(id=id).filter(gstin=data['gstin']).all()
#     else:
#         check = Customer.objects.filter(gstin=data['gstin']).all()
#     if len(check) > 0 :
#         resp['msg'] = "Customer Already Exists in the database"
#     else:
#         try:
#             if (data['id']).isnumeric() and int(data['id']) > 0 :
#                 save_customer = Customer.objects.filter(id = data['id']).update(name = data['name'],phone = data['phone'],address = data['address'],city = data['city'],state = data['state'],pin = data['pin'],statecode = data['statecode'],email = data['email'],gstin = data['gstin'],status = data['status'])
#             else:
#                 save_customer=Customer(name = data['name'],phone = data['phone'],address = data['address'],city = data['city'],state = data['state'],pin = data['pin'],statecode = data['statecode'],email = data['email'],gstin = data['gstin'],status = data['status'],)
#                 save_customer.save()
#                 print(save_customer)
#             resp['status'] = 'success'
#             messages.success(request, 'Customer Successfully saved.')
#         except:
#             resp['status'] = 'failed'
#     return HttpResponse(json.dumps(resp), content_type="application/json")

@login_required
def save_customer(request):
    data = request.POST
    resp = {'status': 'failed'}

    id = data.get('id', '').strip()
    gstin = data.get('gstin', '').strip()

    # ✅ Only check duplicate if GSTIN exists
    if gstin:
        if id.isnumeric() and int(id) > 0:
            check = Customer.objects.exclude(id=id).filter(gstin=gstin)
        else:
            check = Customer.objects.filter(gstin=gstin)

        if check.exists():
            resp['msg'] = "Customer Already Exists in the database"
            return HttpResponse(json.dumps(resp), content_type="application/json")

    try:
        customer_data = dict(
            name=data.get('name'),
            phone=data.get('phone'),
            address=data.get('address'),
            city=data.get('city'),
            state=data.get('state'),
            pin=data.get('pin'),
            statecode=data.get('statecode'),
            email=data.get('email'),
            gstin=gstin,

            sname=data.get('ship_name'),
            sphone=data.get('ship_phone'),
            saddress=data.get('ship_address'),
            scity=data.get('ship_city'),
            sstate=data.get('ship_state'),
            spin=data.get('ship_pin'),
            sstatecode=data.get('ship_statecode'),
            semail=data.get('ship_email'),
            sgstin=data.get('ship_gstin'),

            status=data.get('status')
        )

        if id.isnumeric() and int(id) > 0:
            Customer.objects.filter(id=id).update(**customer_data)
        else:
            Customer.objects.create(**customer_data)

        resp['status'] = 'success'

    except Exception as e:
        resp['error'] = str(e)

    return HttpResponse(json.dumps(resp), content_type="application/json")








@login_required
def delete_customer(request):
    data =  request.POST
    resp = {'status':''}
    try:
        Customer.objects.filter(id = data['id']).delete()
        resp['status'] = 'success'
        messages.success(request, 'Customer Successfully deleted.')
    except:
        resp['status'] = 'failed'
    return HttpResponse(json.dumps(resp), content_type="application/json")


@login_required
def customer_detail(request, pk):
    customer = Customer.objects.get(pk=pk)

    sales = Sales.objects.filter(customer=customer).order_by('-date_added')
    proformas = ProformaSales.objects.filter(customer=customer).order_by('-date_added')


    total_taxable = sales.aggregate(total=Sum('taxable'))['total'] or 0
    total_tax = sales.aggregate(total=Sum('ttax'))['total'] or 0
    total_sales_amount = sales.aggregate(total=Sum('grand_total'))['total'] or 0


    context = {
        'page_title': 'Customer Details',
        'customer': customer,
        'sales': sales,
        'proformas': proformas,
        'total_sales_amount': total_sales_amount,
        'total_taxable':total_taxable,
        'total_tax':total_tax
    }
    return render(request, 'posApp/customer_detail.html', context)







def test(request):
    categories = Category.objects.all()

    g=salesItems.objects.get(id=66)
    context = {
        'categories' : categories,
        'g':g
    }
    return render(request, 'posApp/test.html',context)


@login_required
def pos(request):
    r=request.user
    products = Products.objects.filter(status = 1)
    product_json = []
    if 'cart_item_ids' not in request.session:
        request.session['cart_item_ids'] = []

    cart_item_ids = request.session.get('cart_item_ids', [])
    cartitems = CartItem.objects.filter(id__in=cart_item_ids)


    for product in products:
        product_json.append({'id':product.id, 'name':product.name, 'price':float(product.price)})
    context = {
        'page_title' : "Point of Sale",
        'products' : products,
        'product_json' : json.dumps(product_json),
        'r':r,
        'cartitems':cartitems,
    }

    # return HttpResponse('')
    return render(request, 'posApp/pos3.html',context)








@login_required
def addproductpos(request, id):
    r = request.user.username
    product = Products.objects.get(id=id)

    if request.method == 'POST':
        qty = request.POST.get('product_qty')
        price = request.POST.get('product_price')
        tamount = request.POST.get('product_total')


        if not qty or not price:
            messages.error(request, "Quantity and price are required")
            return redirect('/pos/')

        c = CartItem.objects.create(
            username=r,
            name=product.name,
            code=product.code,
            product_type=product.product_type,
            hsn=product.hsn,
            uom=product.uom,

            qty=qty,
            price=price,
            tamount=tamount,
            dispercent=request.POST.get('product_dispercent', 0),
            dis=request.POST.get('product_dis', 0),
            taxamount=request.POST.get('product_taxamount', 0),
            sgstpercent=request.POST.get('product_sgstpercent', 0),
            sgst=request.POST.get('product_sgst', 0),
            cgstpercent=request.POST.get('product_cgstpercent', 0),
            cgst=request.POST.get('product_cgst', 0),
            igstpercent=request.POST.get('product_igstpercent', 0),
            igst=request.POST.get('product_igst', 0),
            totalamount=request.POST.get('product_totalamount', 0),
        )

        cart_ids = request.session.get("cart_item_ids", [])
        cart_ids.append(c.id)
        request.session["cart_item_ids"] = cart_ids

        return redirect('/pos/')


@login_required
def deleteproductpos(request, id):
    cart_item_ids = request.session.get('cart_item_ids', [])

    if id in cart_item_ids:
        CartItem.objects.filter(id=id).delete()
        cart_item_ids.remove(id)
        request.session['cart_item_ids'] = cart_item_ids

    return redirect('/pos/')


@login_required
def deleteproductposflash(request):
    cart_item_ids = request.session.get('cart_item_ids', [])

    if cart_item_ids:
        CartItem.objects.filter(id__in=cart_item_ids).delete()

    # Clear session cart
    request.session['cart_item_ids'] = []

    return redirect('/')




@login_required
def checkpage(request):
    r=request.user
    products = Products.objects.filter(status = 1)
    cusomers=Customer.objects.all()
    product_json = []
    if 'cart_item_ids' not in request.session:
        request.session['cart_item_ids'] = []

    cart_item_ids = request.session.get('cart_item_ids', [])
    cartitems = CartItem.objects.filter(id__in=cart_item_ids)


    for product in products:
        product_json.append({'id':product.id, 'name':product.name, 'price':float(product.price)})
    context = {
        'page_title' : "Point of Sale",
        'products' : products,
        'product_json' : json.dumps(product_json),
        'r':r,
        'cartitems':cartitems,
        'customers':cusomers,
    }

    # return HttpResponse('')
    return render(request, 'posApp/checkpage.html',context)






@login_required
def checkpageaddcustomer(request):
    if request.method=='POST':
        name = request.POST['name']
        phone = request.POST['phone']
        address = request.POST['address']
        city = request.POST['city']

        state = request.POST['state']
        pin = request.POST['pin']
        statecode = request.POST['statecode']


        email = request.POST['email']
        gstin = request.POST['gstin']
        sname = request.POST['sname']
        sphone = request.POST['sphone']
        saddress = request.POST['saddress']
        scity = request.POST['scity']

        sstate = request.POST['sstate']
        spin = request.POST['spin']
        sstatecode = request.POST['sstatecode']


        semail = request.POST['semail']
        sgstin = request.POST['sgstin']
        c1=Customer(name = name,phone = phone,address = address,city = city,state = state,pin = pin,statecode = statecode,email = email,gstin = gstin,status = 1,sname = sname,sphone = sphone,saddress = saddress,scity = scity,sstate = sstate,spin = spin,sstatecode = sstatecode,semail = semail,sgstin = sgstin)
        c1.save()



        return redirect('/checkpage/')
from django.contrib.contenttypes.models import ContentType


@login_required
def createsale(request, custid):
    if request.method=='POST':
        user_id=request.user
        code = generate_invoice_number()
        customer = Customer.objects.get(id=custid)
        
        subtotal = request.POST['sub_total1']
        grandtotal = request.POST['grand_total1']
        transportmode = request.POST['transportmode']
        vehiclenumber = request.POST['vehiclenumber']
        placeofsupply= request.POST['placeofsupply']
        paymentterms = request.POST['paymentterms']
        
        taxamount = request.POST['taxamount1']
        totaldiscounts = request.POST['total_discount1']
        
        s1=Sales.objects.create(
            user_id=user_id,
            code=code,
            customer=customer,
            sub_total=subtotal,
            grand_total=grandtotal,
            tax_amount=taxamount,
            total_discounts=totaldiscounts,
            transportmode=transportmode,
            vehiclenumber=vehiclenumber,
            placeofsupply=placeofsupply,
            paymentterms=paymentterms
        )
        
        cart_item_ids = request.session.get('cart_item_ids', [])
        c1 = CartItem.objects.filter(id__in=cart_item_ids)
        
        tqty=0
        tcgst=0
        tsgst=0
        tigst=0
        
        for item in c1:
            # Get the ContentType for Sales model
            sales_content_type = ContentType.objects.get_for_model(Sales)
            
            # Update cart item with generic foreign key
            item.content_type = sales_content_type
            item.object_id = s1.id
            item.customer = customer
            item.save()
            
            tqty=tqty+item.qty
            tcgst=tcgst+item.cgst
            tsgst=tsgst+item.sgst
            tigst=tigst+item.igst
            
            p=Products.objects.get(code=item.code)
            if p.product_type!="SERVICE" or p.product_type == 'Service':
                p.stockq-=item.qty
                p.save()
        
        s1.tqty=tqty
        s1.tcgst=tcgst
        s1.tsgst=tsgst
        s1.tigst=tigst
        s1.ttax=tcgst+tsgst+tigst
        s1.taxable=float(subtotal)-float(totaldiscounts)
        s1.save()
        
        grand_total_words = amount_in_words(float(grandtotal))
        grand_total_words=grand_total_words.upper()

        context={
            'sale':s1,
            'cartitems':c1,
            'customer':customer,
            'grand_total_words':grand_total_words,
        }
        
        request.session['cart_item_ids'] = []
        return render(request,"posApp/invoice_page.html",context)


from django.db import transaction


@login_required
def create_proforma(request, custid):
    if request.method == 'POST':
        with transaction.atomic():
            user_id = request.user
            code = generate_proforma_number()
            
            subtotal = request.POST['sub_total1']
            transportmode = request.POST['transportmode']
            vehiclenumber = request.POST['vehiclenumber']
            placeofsupply= request.POST['placeofsupply']
            paymentterms = request.POST['paymentterms']
            grandtotal = request.POST['grand_total1']
            taxamount = request.POST['taxamount1']
            totaldiscounts = request.POST['total_discount1']
            customer = Customer.objects.get(id=custid)
            
            p1 = ProformaSales.objects.create(
                user_id=user_id,
                code=code,
                customer=customer,
                sub_total=subtotal,
                grand_total=grandtotal,
                tax_amount=taxamount,
                total_discounts=totaldiscounts,
                transportmode=transportmode,
                vehiclenumber=vehiclenumber,
                placeofsupply=placeofsupply,
                paymentterms=paymentterms
            )
            
            cart_item_ids = request.session.get('cart_item_ids', [])
            items = CartItem.objects.filter(id__in=cart_item_ids)
            
            tqty = tcgst = tsgst = tigst = 0
            
            for item in items:
                # Get the ContentType for ProformaSales model
                proforma_content_type = ContentType.objects.get_for_model(ProformaSales)
                
                # Update cart item with generic foreign key
                item.content_type = proforma_content_type
                item.object_id = p1.id
                item.customer = customer
                item.save()
                
                tqty += item.qty
                tcgst += item.cgst
                tsgst += item.sgst
                tigst += item.igst
            
            p1.tqty = tqty
            p1.tcgst = tcgst
            p1.tsgst = tsgst
            p1.tigst = tigst
            p1.ttax = tcgst + tsgst + tigst
            p1.taxable = float(subtotal) - float(totaldiscounts)
            p1.save()
            
            grand_total_words = amount_in_words(float(grandtotal))
            grand_total_words=grand_total_words.upper()
            
            context = {
                'sale': p1,
                'cartitems': items,
                'customer': customer,
                'is_proforma': True,
                'grand_total_words': grand_total_words,
            }
            
            request.session['cart_item_ids'] = []
            return render(request, "posApp/proforma_invoice.html", context)


from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.contrib.contenttypes.models import ContentType
from django.db import transaction

from django.utils.safestring import mark_safe


def convert_proforma_to_invoice(request, pid):
    proforma = get_object_or_404(ProformaSales, id=pid)
    
    if proforma.status == 'CONVERTED':
        messages.error(request, mark_safe('Already converted.'))
        return redirect('proforma_sales_list')
    
    # Get proforma cart items
    cart_items = CartItem.objects.filter(
        content_type=ContentType.objects.get_for_model(ProformaSales),
        object_id=proforma.id
    )
    
    # Check stock
    insufficient_stock = []
    for item in cart_items:
        try:
            product = Products.objects.get(code=item.code)
            if product.stockq < item.qty:
                insufficient_stock.append({
                    'product': product.name,
                    'code': product.code,
                    'required': item.qty,
                    'available': product.stockq,
                    'shortage': item.qty - product.stockq
                })
        except Products.DoesNotExist:
            insufficient_stock.append({
                'product': item.name,
                'code': item.code,
                'required': item.qty,
                'available': 0,
                'shortage': item.qty
            })
    
    if insufficient_stock:
        # Create HTML message
        html_message = '''
        <div style="background-color: #fff3cd; border: 1px solid #ffeaa7; border-radius: 8px; padding: 15px; margin: 10px 0;">
            <div style="display: flex; align-items: center; margin-bottom: 10px;">
                <div style="background-color: #dc3545; color: white; border-radius: 50%; width: 30px; height: 30px; display: flex; align-items: center; justify-content: center; margin-right: 10px;">
                    <i class="fas fa-exclamation-triangle"></i>
                </div>
                <h5 style="color: #856404; margin: 0;">
                    <strong>Insufficient Stock</strong>
                </h5>
            </div>
            
            <p style="color: #856404; margin-bottom: 15px;">
                Cannot convert proforma <strong>''' + proforma.code + '''</strong> due to insufficient stock for the following items:
            </p>
            
            <div style="background: white; border-radius: 5px; overflow: hidden; border: 1px solid #dee2e6;">
                <table style="width: 100%; border-collapse: collapse;">
                    <thead>
                        <tr style="background-color: #f8f9fa;">
                            <th style="padding: 10px; text-align: left; border-bottom: 2px solid #dee2e6; color: #495057;">Product</th>
                            <th style="padding: 10px; text-align: center; border-bottom: 2px solid #dee2e6; color: #495057;">Required</th>
                            <th style="padding: 10px; text-align: center; border-bottom: 2px solid #dee2e6; color: #495057;">Available</th>
                            <th style="padding: 10px; text-align: center; border-bottom: 2px solid #dee2e6; color: #495057;">Shortage</th>
                        </tr>
                    </thead>
                    <tbody>
        '''
        
        for item in insufficient_stock:
            html_message += f'''
                        <tr style="border-top: 1px solid #dee2e6;">
                            <td style="padding: 10px; border-bottom: 1px solid #dee2e6;">
                                <div style="font-weight: 500;">{item['product']}</div>
                                <div style="font-size: 12px; color: #6c757d;">Code: {item['code']}</div>
                            </td>
                            <td style="padding: 10px; text-align: center; border-bottom: 1px solid #dee2e6;">{item['required']}</td>
                            <td style="padding: 10px; text-align: center; border-bottom: 1px solid #dee2e6;">{item['available']}</td>
                            <td style="padding: 10px; text-align: center; border-bottom: 1px solid #dee2e6; color: #dc3545; font-weight: bold;">{item['shortage']}</td>
                        </tr>
            '''
        
        html_message += '''
                    </tbody>
                </table>
            </div>
            
            <div style="margin-top: 15px; padding: 10px; background-color: #f8f9fa; border-radius: 5px;">
                <p style="margin: 0; color: #495057; font-size: 14px;">
                    <i class="fas fa-info-circle"></i> Please restock these items before converting to invoice.
                </p>
            </div>
        </div>
        '''
        
        # Use mark_safe to render HTML
        messages.error(request, mark_safe(html_message))
        return redirect('proforma_sales_list')
    
    try:
        with transaction.atomic():
            # 1. Create the sale
            sale = Sales.objects.create(
                user_id=proforma.user_id,
                code=generate_invoice_number(),
                customer=proforma.customer,
                sub_total=proforma.sub_total,
                grand_total=proforma.grand_total,
                tax_amount=proforma.tax_amount,
                total_discounts=proforma.total_discounts,
                tqty=proforma.tqty,
                tcgst=proforma.tcgst,
                tsgst=proforma.tsgst,
                tigst=proforma.tigst,
                ttax=proforma.ttax,
                taxable=proforma.taxable,
                transportmode=proforma.transportmode,
                vehiclenumber=proforma.vehiclenumber,
                placeofsupply=proforma.placeofsupply,
                paymentterms=proforma.paymentterms
            )
            
            # 2. Create NEW cart items for sale (KEEP proforma items)
            sales_content_type = ContentType.objects.get_for_model(Sales)
            
            for item in cart_items:
                # Create copy for sale
                CartItem.objects.create(
                    username=item.username,
                    content_type=sales_content_type,
                    object_id=sale.id,
                    customer=proforma.customer,
                    product_type=item.product_type,   

                    name=item.name,
                    code=item.code,
                    hsn=item.hsn,
                    uom=item.uom,
                    qty=item.qty,
                    price=item.price,
                    tamount=item.tamount,
                    dispercent=item.dispercent,
                    dis=item.dis,
                    taxamount=item.taxamount,
                    sgstpercent=item.sgstpercent,
                    sgst=item.sgst,
                    cgstpercent=item.cgstpercent,
                    cgst=item.cgst,
                    igstpercent=item.igstpercent,
                    igst=item.igst,
                    totalamount=item.totalamount
                )
                
                # Update stock
                pr = Products.objects.get(code=item.code)
                if pr.product_type!="SERVICE" or pr.product_type == 'Service':
                    pr.stockq-=item.qty
                    pr.save()
           
            
            # 3. Mark proforma as converted (but keep it!)
            proforma.status = 'CONVERTED'
            proforma.converted_sale = sale
            proforma.save()
            
            messages.success(request, f'Proforma converted to Invoice: {sale.code}')
            return redirect('invoicepage', sale.code)
            
    except Exception as e:
        messages.error(request, f'Error: {str(e)}')
        return redirect('proforma_sales_list')


@login_required
def checkout_modal(request):
    grand_total = 0
    if 'grand_total' in request.GET:
        grand_total = request.GET['grand_total']
    context = {
        'grand_total' : grand_total,
    }
    return render(request, 'posApp/checkout.html',context)

@login_required
def save_pos(request):
    resp = {'status':'failed','msg':''}
    data = request.POST
    pref = datetime.now().year + datetime.now().year
    i = 1
    while True:
        code = '{:0>5}'.format(i)
        i += int(1)
        check = Sales.objects.filter(code = str(pref) + str(code)).all()
        if len(check) <= 0:
            break
    code = str(pref) + str(code)

    try:
        sales = Sales(code=code, sub_total = data['sub_total'], tax = data['tax'], tax_amount = data['tax_amount'], grand_total = data['grand_total'], tendered_amount = data['tendered_amount'], amount_change =data['amount_change']).save()
        sale_id = Sales.objects.last().pk
        i = 0
        t={}
        for prod in data.getlist('product_id[]'):
            product_id = prod
            sale = Sales.objects.filter(id=sale_id).first()
            product = Products.objects.filter(id=product_id).first()
            qty = data.getlist('qty[]')[i]
            price = data.getlist('price[]')[i]
            total = float(qty) * float(price)
            t.update({product:(f"Price{price}   Q={qty} total={total}")})
            print({'sale_id' : sale, 'product_id' : product, 'qty' : qty, 'price' : price, 'total' : total})
            salesItems(sale_id = sale, product_id = product, qty = qty, price = price, total = total).save()
            i += int(1)
        resp['status'] = 'success'
        resp['sale_id'] = sale_id

        # b=f'''Invoice No:
        #         From: Grozz
        #         To: Naseer
        #         Date: {datetime.datetime.now()}
        #         Products:{t}



        #         Total Amount Paid: {data['grand_total']}

        #         Staff:{request.user.id}-{request.user}
        #         ''',

        # account_sid = 'AC83f74fdbefb8d0ef569db4a94ec386ee'
        # auth_token = '33d2b1651e514e51118ee4c2b7a8e2a5'
        # client = Client(account_sid, auth_token)

        # message = client.messages.create(
        # from_='+17069178719',
        # body=t,

        # to='+917034859573'
        # )

        # print(message.sid)


        # m = client.messages.create(
        # from_='+17069178719',
        # body="Invoice No:"
        #         # ----------------------------------------------
        #         # From: Grozz
        #         # To: Naseer
        #         # Date: {datetime.datetime.now()}
        #         # Products:{t}



        #         # Total Amount Paid: {data['grand_total']}

        #         # Staff:{request.user.id}-{request.user}
        #         # ",
        # to='+917034859573'
        # )


        # print(m.sid)
        messages.success(request, "Sale Record has been saved.")
        return render(request,"invoice_page.html")
    except:
        resp['msg'] = "An error occured"
        print("Unexpected error:", sys.exc_info()[0])
    return HttpResponse(json.dumps(resp),content_type="application/json")



# @login_required
# def invoicepage(request,code):
#     sale=Sales.objects.get(code=code)

#     c1 = CartItem.objects.filter(sale=sale)

#     print(c1)
#     grand_total=sale.grand_total
#     print("Cart count:", c1.count())

#     cu1=sale.customer
#     grand_total_words = amount_in_words(float(grand_total))
#     grand_total_words=grand_total_words.upper()

#     context={
#             'cartitems':c1,
#             'customer':cu1,
#             'grand_total_words':grand_total_words,


#         'sale':sale,
#     }


#     return render(request, 'posApp/invoice_page.html',context)


@login_required
def invoicepage(request, code):
    sale = get_object_or_404(Sales, code=code)
    
    # Check if this sale was converted from a proforma
    try:
        original_proforma = ProformaSales.objects.get(converted_sale=sale)
        proforma_code = original_proforma.code
    except ProformaSales.DoesNotExist:
        proforma_code = None
    
    cartitems = sale.cart_items.all()
    grand_total_words = amount_in_words(float(sale.grand_total)).upper()
    
    return render(request, 'posApp/invoice_page.html', {
        'sale': sale,
        'cartitems': cartitems,
        'customer': sale.customer,
        'grand_total_words': grand_total_words,
        'proforma_code': proforma_code,  # Add this
    })





@login_required
def receipt(request):
    id = request.GET.get('id')
    sales = Sales.objects.filter(id = id).first()
    transaction = {}
    for field in Sales._meta.get_fields():
        if field.related_model is None:
            transaction[field.name] = getattr(sales,field.name)
    if 'tax_amount' in transaction:
        # transaction['tax_amount'] = format(float(transaction['tax_amount']))
        transaction['tax_amount'] = float("{:.2f}".format(transaction['tax_amount']))

    ItemList = salesItems.objects.filter(sale_id = sales).all()
    context = {
        "transaction" : transaction,
        "transactionchange" : transaction["amount_change"],

        "salesItems" : ItemList
    }

    return render(request, 'posApp/receipt2.html',context)
    # return HttpResponse('')

@login_required
def salesList(request):
    sales = Sales.objects.all()
    sale_data = []
    for sale in sales:
        data = {}
        for field in sale._meta.get_fields(include_parents=False):
            if field.related_model is None:
                data[field.name] = getattr(sale,field.name)
        data['items'] = salesItems.objects.filter(sale_id = sale).all()
        data['item_count'] = len(data['items'])
        if 'tax_amount' in data:
            data['tax_amount'] = format(float(data['tax_amount']),'.2f')
        # print(data)
        sale_data.append(data)
    # print(sale_data)
    context = {
        'page_title':'Sales Transactions',
        'sale_data':sales,
    }
    # return HttpResponse('')
    return render(request, 'posApp/sales.html',context)







@login_required
def delete_sale(request):
    resp = {'status':'failed', 'msg':''}
    id = request.POST.get('id')
    try:
        delete = Sales.objects.filter(id = id).delete()
        resp['status'] = 'success'
        messages.success(request, 'Sale Record has been deleted.')
    except:
        resp['msg'] = "An error occured"
        print("Unexpected error:", sys.exc_info()[0])
    return HttpResponse(json.dumps(resp), content_type='application/json')


@login_required
def proforma_sales_list(request):
    proformas = ProformaSales.objects.all().order_by('date_added')

    context = {
        'page_title': 'Proforma Sales',
        'proforma_data': proformas,
    }
    return render(request, 'posApp/proformas.html', context)

@login_required
def delete_proforma(request):
    resp = {'status': 'failed', 'msg': ''}
    pid = request.POST.get('id')

    try:
        proforma = ProformaSales.objects.get(id=pid)

        # ❌ Do not allow delete if already converted
        if proforma.status == 'CONVERTED':
            resp['msg'] = "Converted proforma cannot be deleted"
            return JsonResponse(resp)

        proforma.delete()
        resp['status'] = 'success'
        messages.success(request, 'Proforma deleted successfully.')

    except ProformaSales.DoesNotExist:
        resp['msg'] = "Proforma not found"
    except Exception as e:
        resp['msg'] = str(e)

    return JsonResponse(resp)


@login_required
def proforma_invoice(request, pid):
    proforma = get_object_or_404(ProformaSales, id=pid)
    
    # Get cart items from proforma (they still exist!)
    cartitems = proforma.cart_items.all()
    
    grand_total_words = amount_in_words(float(proforma.grand_total)).upper()
    
    context = {
        'sale': proforma,
        'cartitems': cartitems,
        'customer': proforma.customer,
        'is_proforma': True,
        'grand_total_words': grand_total_words,
    }
    
    # Add converted info if applicable
    if proforma.status == 'CONVERTED' and proforma.converted_sale:
        context['converted_to'] = proforma.converted_sale.code
    
    return render(request, 'posApp/proforma_invoice.html', context)

@login_required
def proforma_invoice_by_code(request, code):
    proforma = get_object_or_404(ProformaSales, code=code)
    return redirect('proforma_invoice', proforma.id)



from django.shortcuts import render, get_object_or_404
from django.db.models import Q, Sum
from django.utils import timezone
from datetime import datetime, date, timedelta
from decimal import Decimal
import json

from django.template.loader import render_to_string

@login_required
def customer_ledger(request):
    """Customer Ledger View (Sales + Payments)"""

    company_info = {
        'name': 'CRUST N CRUMB FOOD INNOVATIONS INDIA PRIVATE LIMITED',
        'address': 'Block No. 32, Kinfra Small Industries Park, Nellad, Muvatupuzha',
        'city_state': 'ERNAKULAM - 686663',
        'phone': '914842597700',
        'fax': '914842769500',
        'email': 'contact@crustncrumb.com',
        'website': 'www.crustncrumb.com'
    }

    # ----------------------------
    # Date range
    # ----------------------------
    from_date_str = request.GET.get('from_date')
    to_date_str = request.GET.get('to_date')

    today = timezone.now().date()
    if today.month < 4:
        default_from = date(today.year - 1, 4, 1)
        default_to = date(today.year, 3, 31)
    else:
        default_from = date(today.year, 4, 1)
        default_to = date(today.year + 1, 3, 31)

    try:
        from_date = datetime.strptime(from_date_str, '%Y-%m-%d').date() if from_date_str else default_from
        to_date = datetime.strptime(to_date_str, '%Y-%m-%d').date() if to_date_str else default_to
    except:
        from_date = default_from
        to_date = default_to

    customers = Customer.objects.filter(status=1).order_by('name')

    selected_customer = None
    ledger_entries = []
    opening_balance = 0.0
    total_debit = 0.0
    total_credit = 0.0
    closing_balance = 0.0

    # ----------------------------
    # Customer selected
    # ----------------------------
    customer_id = request.GET.get('customer_id')
    if customer_id:
        selected_customer = get_object_or_404(Customer, id=customer_id, status=1)

        # ----------------------------
        # Opening balance
        # Sales - Payments before from_date
        # ----------------------------
        opening_sales = Sales.objects.filter(
            customer=selected_customer,
            date_added__date__lt=from_date
        ).aggregate(total=Sum('grand_total'))['total'] or 0

        opening_payments = Payment.objects.filter(
            customer=selected_customer,
            date__lt=from_date
        ).aggregate(total=Sum('amount'))['total'] or 0

        opening_balance = float(opening_sales) - float(opening_payments)
        running_balance = opening_balance

        # ----------------------------
        # Sales entries
        # ----------------------------
        sales = Sales.objects.filter(
            customer=selected_customer,
            date_added__date__gte=from_date,
            date_added__date__lte=to_date
        )

        for sale in sales:
            amount = float(sale.grand_total)
            running_balance += amount
            total_debit += amount

            ledger_entries.append({
                'date': sale.date_added.date(),
                'voucher_no': sale.code,
                'voucher_type': 'CI',
                'narration': f'Sales Invoice - {sale.code}',
                'debit': amount,
                'credit': 0.0,
                'balance': running_balance
            })

        # ----------------------------
        # Payment entries
        # ----------------------------
        payments = Payment.objects.filter(
            customer=selected_customer,
            date__gte=from_date,
            date__lte=to_date
        )

        for payment in payments:
            amount = float(payment.amount)
            running_balance -= amount
            total_credit += amount

            ledger_entries.append({
                'date': payment.date,
                'voucher_no': payment.voucher_no,
                'voucher_type': 'RV',
                'narration': payment.narration or f'Payment - {payment.payment_type}',
                'debit': 0.0,
                'credit': amount,
                'balance': running_balance
            })

        # ----------------------------
        # Sort by date
        # ----------------------------
        ledger_entries.sort(key=lambda x: x['date'])
        closing_balance = running_balance

    context = {
        'company_info': company_info,
        'customers': customers,
        'selected_customer': selected_customer,
        'from_date': from_date,
        'to_date': to_date,
        'ledger_entries': ledger_entries,
        'opening_balance': opening_balance,
        'total_debit': total_debit,
        'total_credit': total_credit,
        'closing_balance': closing_balance,
    }

    return render(request, 'posApp/customer_ledger.html', context)

@login_required
def add_payment(request):
    """Simple payment form - handles both GET and POST"""
    
    if request.method == 'POST':
        try:
            # Get form data
            customer_id = request.POST.get('customer_id')
            date_str = request.POST.get('date')
            amount = request.POST.get('amount')
            payment_type = request.POST.get('payment_type', 'CASH')
            reference_no = request.POST.get('reference_no', '')
            narration = request.POST.get('narration', '')
            
            # Validate required fields
            if not customer_id or not date_str or not amount:
                messages.error(request, 'Customer, date, and amount are required')
                return redirect('add_payment')
            
            # Get customer
            customer = get_object_or_404(Customer, id=customer_id, status=1)
            
            # Parse date
            payment_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            
            # Generate voucher number
            today = timezone.now().date()
            year_month = today.strftime('%y%m')  # YYMM format
            
            # Find last payment for this month
            last_payment = Payment.objects.filter(
                voucher_no__startswith=f'RVG{year_month}'
            ).order_by('-voucher_no').first()
            
            if last_payment:
                try:
                    last_num = int(last_payment.voucher_no[-4:])
                    new_num = last_num + 1
                except:
                    new_num = 1
            else:
                new_num = 1
            
            voucher_no = f"RVG{year_month}{new_num:04d}"
            
            # Create payment
            payment = Payment.objects.create(
                customer=customer,
                date=payment_date,
                voucher_no=voucher_no,
                payment_type=payment_type,
                amount=float(amount),
                reference_no=reference_no,
                narration=narration,
            )
            
            messages.success(request, f'Payment {voucher_no} of ₹{amount} added successfully!')
            return redirect('add_payment')
            
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
            return redirect('add_payment')
    
    # GET request - show the form
    customers = Customer.objects.filter(status=1).order_by('name')
    
    # Get today's date for default
    today = timezone.now().date().strftime('%Y-%m-%d')
    
    context = {
        'customers': customers,
        'today': today,
        'payment_types': Payment.PAYMENT_TYPES,
    }
    
    return render(request, 'posApp/add_payment.html', context)

from xhtml2pdf import pisa
from django.templatetags.static import static
from django.conf import settings
import os

@login_required
def customer_ledger_pdf(request, customer_id):
    customer = get_object_or_404(Customer, id=customer_id)

    # ---------------- DATE RANGE ----------------
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')

    try:
        from_date_obj = datetime.strptime(from_date, '%Y-%m-%d').date()
    except:
        from_date_obj = date(2025, 4, 1)

    try:
        to_date_obj = datetime.strptime(to_date, '%Y-%m-%d').date()
    except:
        to_date_obj = date(2026, 3, 31)

    # ---------------- FETCH DATA ----------------
    sales = Sales.objects.filter(
        customer=customer,
        date_added__date__gte=from_date_obj,
        date_added__date__lte=to_date_obj
    )

    payments = Payment.objects.filter(
        customer=customer,
        date__gte=from_date_obj,
        date__lte=to_date_obj
    )

    # ---------------- COMBINE TRANSACTIONS ----------------
    transactions = []

    for sale in sales:
        transactions.append({
            'date_obj': sale.date_added.date(),
            'date': sale.date_added.strftime('%d-%m-%Y'),
            'voucher_no': sale.code,
            'narration': f'Sales - {sale.code}',
            'debit': sale.grand_total or 0,
            'credit': 0,
        })

    for payment in payments:
        transactions.append({
            'date_obj': payment.date,
            'date': payment.date.strftime('%d-%m-%Y'),
            'voucher_no': payment.voucher_no,
            'narration': payment.narration or f'Payment - {payment.voucher_no}',
            'debit': 0,
            'credit': payment.amount or 0,
        })

    # ---------------- SORT BY DATE ----------------
    transactions.sort(key=lambda x: x['date_obj'])

    # ---------------- RUNNING BALANCE ----------------
    running_balance = 0
    for t in transactions:
        running_balance += t['debit']
        running_balance -= t['credit']
        t['balance'] = running_balance

    # ---------------- CONTEXT ----------------
    logo_path = os.path.join(settings.BASE_DIR, 'static',  'logo.png')
    logo_url=''
    # Check if file exists, use placeholder if not
    if os.path.exists(logo_path):
        # Use file:// protocol for local files
        logo_url = f'file://{logo_path}'
    else:
        logo_url = None
    context = {
        'company_info': {
            'name': 'CHENGOS TRADING SOLUTION',
            'address': '6/545, NADUKKANDIYIL BUILDING, MORAYUR, MALAPPURAM, KERALA - 673642',
            'phone': '+91 7012159893',
            'email': 'Your Email',
            'logo': logo_url,
        },
        'customer': customer,
        'from_date': from_date_obj.strftime('%d-%m-%Y'),
        'to_date': to_date_obj.strftime('%d-%m-%Y'),
        'transactions': transactions,
        'closing_balance': running_balance,
    }

    # ---------------- RENDER PDF ----------------
    html = render_to_string('posApp/ledger_pdf.html', context)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = (
        f'attachment; filename="ledger_{customer.name}_{date.today()}.pdf"'
    )

    pisa_status = pisa.CreatePDF(
        src=html,
        dest=response,
        encoding='UTF-8'
    )

    if pisa_status.err:
        return HttpResponse('Error generating PDF', status=500)

    return response


from django.http import JsonResponse

@login_required
def ledger_debug(request):
    """Debug view to check if ledger is working"""
    # Test if we can fetch data
    test_customer = Customer.objects.first()
    test_sales = Sales.objects.filter(customer=test_customer).count() if test_customer else 0
    
    debug_info = {
        'total_customers': Customer.objects.count(),
        'total_sales': Sales.objects.count(),
        'test_customer': test_customer.name if test_customer else 'No customers',
        'test_sales_count': test_sales,
        'is_authenticated': request.user.is_authenticated,
        'user': str(request.user),
    }
    
    return JsonResponse(debug_info)


from django.views.decorators.csrf import csrf_exempt

from django.db.models import Sum
from datetime import datetime
from django.utils import timezone


@login_required
def payments_list(request):
    """Display list of all payments"""
    payments = Payment.objects.all().order_by('-date', '-id')
    
    # Calculate total amount
    total_amount = payments.aggregate(total=Sum('amount'))['total'] or 0
    
    context = {
        'page_title': 'Payments List',
        'payments': payments,
        'customers': Customer.objects.filter(status=1).order_by('name'),
        'payment_types': Payment.PAYMENT_TYPES,
        'total_amount': total_amount,
    }
    return render(request, 'posApp/payments.html', context)

@login_required
@csrf_exempt
def get_payment(request):
    """Get payment details for editing"""
    resp = {'status': 'failed', 'message': ''}
    
    try:
        payment_id = request.GET.get('id')
        payment = Payment.objects.get(id=payment_id)
        
        resp['status'] = 'success'
        resp['payment'] = {
            'id': payment.id,
            'customer_id': payment.customer.id,
            'date': payment.date.strftime('%Y-%m-%d'),
            'amount': payment.amount,
            'payment_type': payment.payment_type,
            'reference_no': payment.reference_no or '',
            'narration': payment.narration or '',
        }
        
    except Payment.DoesNotExist:
        resp['message'] = 'Payment not found.'
    except Exception as e:
        resp['message'] = f'Error: {str(e)}'
        
    return JsonResponse(resp)

@login_required
def update_payment(request):
    """Update existing payment"""
    if request.method == 'POST':
        try:
            payment_id = request.POST.get('payment_id')
            customer_id = request.POST.get('customer_id')
            date_str = request.POST.get('date')
            amount = request.POST.get('amount')
            payment_type = request.POST.get('payment_type', 'CASH')
            reference_no = request.POST.get('reference_no', '')
            narration = request.POST.get('narration', '')
            
            # Validate required fields
            if not payment_id or not customer_id or not date_str or not amount:
                messages.error(request, 'All required fields must be filled')
                return redirect('payments_list')
            
            # Get payment and customer
            payment = get_object_or_404(Payment, id=payment_id)
            customer = get_object_or_404(Customer, id=customer_id, status=1)
            
            # Parse date
            payment_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            
            # Update payment
            payment.customer = customer
            payment.date = payment_date
            payment.amount = float(amount)
            payment.payment_type = payment_type
            payment.reference_no = reference_no
            payment.narration = narration
            payment.save()
            
            messages.success(request, f'Payment {payment.voucher_no} updated successfully!')
            
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    return redirect('payments_list')

@login_required
@csrf_exempt
def delete_payment(request):
    """Delete a payment"""
    resp = {'status': 'failed', 'message': ''}
    
    if request.method == 'POST':
        try:
            payment_id = request.POST.get('id')
            if not payment_id:
                resp['message'] = 'Payment ID is required.'
                return JsonResponse(resp, status=400)
            
            payment = Payment.objects.get(id=payment_id)
            voucher_no = payment.voucher_no
            payment.delete()
            
            resp['status'] = 'success'
            resp['message'] = f'Payment {voucher_no} deleted successfully.'
            
            return JsonResponse(resp)
            
        except Payment.DoesNotExist:
            resp['message'] = 'Payment not found.'
            return JsonResponse(resp, status=404)
            
        except Exception as e:
            resp['message'] = f'Error: {str(e)}'
            return JsonResponse(resp, status=500)
    
    resp['message'] = 'Invalid request method.'
    return JsonResponse(resp, status=405)