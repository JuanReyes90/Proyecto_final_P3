const mongoose = require('mongoose');
const Contacto = require('../models/Contacto');

// Responde 400 si el :id no tiene formato de ObjectId de MongoDB
const idNoValido = (id, res) => {
  if (!mongoose.isValidObjectId(id)) {
    res.status(400).json({ mensaje: 'ID de contacto no válido' });
    return true;
  }
  return false;
};

// GET /api/contactos
const obtenerContactos = async (req, res) => {
  try {
    const contactos = await Contacto.find().sort({ createdAt: -1 });
    res.status(200).json(contactos);
  } catch (error) {
    res.status(500).json({ mensaje: 'Error al obtener contactos', error: error.message });
  }
};

// GET /api/contactos/:id
const obtenerContactoPorId = async (req, res) => {
  if (idNoValido(req.params.id, res)) return;
  try {
    const contacto = await Contacto.findById(req.params.id);
    if (!contacto) {
      return res.status(404).json({ mensaje: 'Contacto no encontrado' });
    }
    res.status(200).json(contacto);
  } catch (error) {
    res.status(500).json({ mensaje: 'Error al buscar contacto', error: error.message });
  }
};

// POST /api/contactos
const crearContacto = async (req, res) => {
  try {
    const nuevoContacto = new Contacto(req.body);
    const contactoGuardado = await nuevoContacto.save();
    res.status(201).json(contactoGuardado);
  } catch (error) {
    res.status(400).json({ mensaje: 'Error al crear contacto', error: error.message });
  }
};

// PUT /api/contactos/:id
const actualizarContacto = async (req, res) => {
  if (idNoValido(req.params.id, res)) return;
  try {
    const contactoActualizado = await Contacto.findByIdAndUpdate(
      req.params.id,
      req.body,
      { new: true, runValidators: true }
    );
    if (!contactoActualizado) {
      return res.status(404).json({ mensaje: 'Contacto no encontrado' });
    }
    res.status(200).json(contactoActualizado);
  } catch (error) {
    res.status(400).json({ mensaje: 'Error al actualizar contacto', error: error.message });
  }
};

// DELETE /api/contactos/:id
const eliminarContacto = async (req, res) => {
  if (idNoValido(req.params.id, res)) return;
  try {
    const contactoEliminado = await Contacto.findByIdAndDelete(req.params.id);
    if (!contactoEliminado) {
      return res.status(404).json({ mensaje: 'Contacto no encontrado' });
    }
    res.status(200).json({ mensaje: 'Contacto eliminado correctamente' });
  } catch (error) {
    res.status(500).json({ mensaje: 'Error al eliminar contacto', error: error.message });
  }
};

module.exports = {
  obtenerContactos,
  obtenerContactoPorId,
  crearContacto,
  actualizarContacto,
  eliminarContacto
};