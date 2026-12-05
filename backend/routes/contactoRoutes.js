const express = require('express');
const router = express.Router();
const {
  obtenerContactos,
  obtenerContactoPorId,
  crearContacto,
  actualizarContacto,
  eliminarContacto
} = require('../controllers/contactoController');

router.get('/', obtenerContactos);
router.get('/:id', obtenerContactoPorId);
router.post('/', crearContacto);
router.put('/:id', actualizarContacto);
router.delete('/:id', eliminarContacto);

module.exports = router;