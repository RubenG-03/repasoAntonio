# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models
from datetime import timedelta
from odoo.exceptions import UserError, ValidationError

class Property(models.Model):
    _name = "estate.property"
    

    def _fecha_tres_meses(modelo):
        return fields.Date.today() + timedelta(days = 90) 

    active = fields.Boolean(default = True)
    name = fields.Char(required = True)
    description = fields.Text(string = "Descripción de la propiedad")
    post_code = fields.Char(string = "Código postal")
    date_availability = fields.Date(copy = False, default = _fecha_tres_meses)
    expected_price = fields.Float(required = True)
    selling_price = fields.Float(readonly = True, copy = False)
    bedrooms = fields.Integer(default = 2)
    living_area = fields.Integer()
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    garden_orientation = fields.Selection(selection=[
                                            ('N', 'North'),
                                            ('S','South'),
                                            ('E', 'East'),
                                            ('W', 'West')])
                                            
    state = fields.Selection(required = True, copy = False, default= 'new', selection=[
                                            ('new', 'New'),
                                            ('offer_received','Offer Received'),
                                            ('offer_accepted', 'Offer Accepted'),
                                            ('sold', 'Sold'),
                                            ('canceled', 'Canceled')])
    
    property_type_id = fields.Many2one("estate.property.type", "Property Type")

    user_id = fields.Many2one('res.users', string='Salesperson', default=lambda self: self.env.user)

    partner_id = fields.Many2one('res.partner', string='Buyer')

    tag_ids = fields.Many2many('estate.property.tag', 'Tags')

    offer_ids = fields.One2many('estate.property.offer', 'property_id', string = 'Offers')

    def action_set_property_sold(self):
        for record in self:
            if record.state == "canceled" :
                raise UserError("No se puede vender una propiedad que está cancelada.")
            else:
                record.write({'state': "sold"})
        return True
    
    def action_set_property_canceled(self):
        for record in self:
            if record.state == "sold" :
                raise UserError("No se puede cancelar una una propiedad que está vendida.")
            else:
                record.write({'state': "canceled"})
        return True