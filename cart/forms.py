from django import forms

class CartAddProductForm(forms.Form):
    """Form for adding a product to the cart."""
    quantity = forms.IntegerField(
        min_value=1,
        max_value=20,
        initial=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control quantity-input',
            'style': 'width: 70px;',
            'min': '1',
            'max': '20',
        })
    )
    override = forms.BooleanField(
        required=False,
        initial=False,
        widget=forms.HiddenInput
    )


class CartUpdateProductForm(CartAddProductForm):
    """
    Form for updating product quantities in the cart.
    Extends CartAddProductForm to allow setting override to True.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['override'].initial = True
