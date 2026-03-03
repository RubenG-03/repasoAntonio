# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models, api
from datetime import timedelta
from odoo.exceptions import UserError

class PropertyOffer(models.Model):
    _name = "estate.property.offer"

    _order = "price desc"


    price = fields.Float(required=True)

    status = fields.Selection(selection=[
                                            ('accepted', 'Accepted'),
                                            ('rejected','Rejected')])
    
    property_id = fields.Many2one('estate.property' )

    partner_id = fields.Many2one('res.partner', string='Buyer')

    validity = fields.Integer(required = True, default = 7)

    date_deadline = fields.Date(compute = "_compute_date_deadline", inverse = "_inverse_date_deadline")


    _sql_constraints = [
        ('check_price_positive', 'CHECK(price > 0)',
         'El precio de la oferta tiene que ser mayor que 0.')
    ]



    @api.depends('validity')
    def _compute_date_deadline(self):
        for record in self:
            if (record.create_date):
                record.date_deadline = record.create_date.date() + timedelta(days=record.validity)
            else:
                record.date_deadline = fields.Date.today() + timedelta(days=record.validity)
    
    def _inverse_date_deadline(self):
        for record in self:
            if (record.create_date):
                record.validity = (record.date_deadline - record.create_date.date()).days
            else:
                record.validity = (record.date_deadline - fields.Date.today()).days

    
    def action_set_offer_accepted(self):
        for record in self:
            for offer in record.property_id.offer_ids :
                if offer.status == "accepted":
                    raise UserError("Ya existe otra oferta aceptada")

            record.write({'status': "accepted"})

            record.property_id.write({'selling_price': record.price,
                                       'partner_id': record.partner_id})

        return True
    

    def action_set_offer_rejected(self):
        for record in self:
            record.write({'status': "rejected"})

        return True