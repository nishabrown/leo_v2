# -*- coding: utf-8 -*-
# from odoo import http


# class Leo(http.Controller):
#     @http.route('/leo/leo/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/leo/leo/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('leo.listing', {
#             'root': '/leo/leo',
#             'objects': http.request.env['leo.leo'].search([]),
#         })

#     @http.route('/leo/leo/objects/<model("leo.leo"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('leo.object', {
#             'object': obj
#         })
