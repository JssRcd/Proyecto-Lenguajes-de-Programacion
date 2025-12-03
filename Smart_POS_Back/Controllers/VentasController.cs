using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Smart_POS_Back.Data;
using Smart_POS_Back.Models;

namespace Smart_POS_Back.Controllers;

[Route("api/[controller]")]
[ApiController]
public class VentasController : ControllerBase
{
    private readonly AppDbContext _context;

    public VentasController(AppDbContext context)
    {
        _context = context;
    }

    [HttpPost]
    public async Task<ActionResult<Venta>> PostVenta(Venta venta)
    {
        // Usamos transacción para que todo se guarde o nada se guarde
        using var transaction = await _context.Database.BeginTransactionAsync();
        try
        {
            venta.Fecha = DateTime.Now;

            // -------------------------------------------------------
            // PASO 1: Validar Stock y Actualizar Productos (En Memoria)
            // -------------------------------------------------------
            if (venta.Detalles != null)
            {
                foreach (var detalle in venta.Detalles)
                {
                    // Buscamos el producto en la BD
                    var producto = await _context.Productos.FindAsync(detalle.ProductoId);
                    
                    if (producto == null) 
                        throw new Exception($"Producto con ID {detalle.ProductoId} no encontrado.");
                    
                    if (producto.Stock < detalle.Cantidad) 
                        throw new Exception($"Stock insuficiente para '{producto.Nombre}'. Disponible: {producto.Stock}");

                    // Descontamos el stock (EF Core rastrea este cambio automáticamente)
                    producto.Stock -= detalle.Cantidad;
                }
            }

            // -------------------------------------------------------
            // PASO 2: Agregar la Venta al Contexto
            // -------------------------------------------------------
            _context.Ventas.Add(venta);

            // -------------------------------------------------------
            // PASO 3: Guardar TODO en la Base de Datos (Un solo SaveChanges)
            // -------------------------------------------------------
            // Esto generará los INSERT de Venta, INSERT de Detalles y UPDATE de Productos
            await _context.SaveChangesAsync();
            
            // Confirmar transacción
            await transaction.CommitAsync();

            return CreatedAtAction("GetVenta", new { id = venta.Id }, venta);
        }
        catch (Exception ex)
        {
            // Si algo falla (ej. sin stock), deshacemos todo
            await transaction.RollbackAsync();
            return BadRequest($"Error procesando la venta: {ex.Message}");
        }
    }
    
    [HttpGet("{id}")]
    public async Task<ActionResult<Venta>> GetVenta(int id)
    {
        var venta = await _context.Ventas
            .Include(v => v.Detalles!)
            .ThenInclude(d => d.Producto)
            .FirstOrDefaultAsync(v => v.Id == id);

        if (venta == null) return NotFound();

        return venta;
    }
}