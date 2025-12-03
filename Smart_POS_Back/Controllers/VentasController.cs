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

    // POST: api/ventas
    // Recibe un JSON complejo con la venta y sus detalles
    [HttpPost]
    public async Task<ActionResult<Venta>> PostVenta(Venta venta)
    {
        // Usamos una transacción para asegurar integridad (Requisito "Proceso Importante")
        using var transaction = await _context.Database.BeginTransactionAsync();
        try
        {
            // 1. Guardar Venta (Encabezado)
            venta.Fecha = DateTime.Now;
            _context.Ventas.Add(venta);
            await _context.SaveChangesAsync(); // Esto genera el ID de la venta

            // 2. Procesar Detalles y descontar Stock
            if (venta.Detalles != null)
            {
                foreach (var detalle in venta.Detalles)
                {
                    detalle.VentaId = venta.Id; // Asignamos el ID generado arriba
                    
                    // Buscar producto para descontar stock
                    var producto = await _context.Productos.FindAsync(detalle.ProductoId);
                    if (producto == null) throw new Exception("Producto no existe");
                    
                    if (producto.Stock < detalle.Cantidad) 
                        throw new Exception($"Stock insuficiente para {producto.Nombre}");

                    producto.Stock -= detalle.Cantidad; // Descontar stock
                    _context.Entry(producto).State = EntityState.Modified;
                }
                
                // Guardar los detalles
                _context.DetalleVentas.AddRange(venta.Detalles);
                await _context.SaveChangesAsync();
            }

            // Confirmar transacción
            await transaction.CommitAsync();

            return CreatedAtAction("GetVenta", new { id = venta.Id }, venta);
        }
        catch (Exception ex)
        {
            await transaction.RollbackAsync();
            return BadRequest($"Error en la venta: {ex.Message}");
        }
    }
    
    // GET: api/ventas/5
    [HttpGet("{id}")]
    public async Task<ActionResult<Venta>> GetVenta(int id)
    {
        var venta = await _context.Ventas
            .Include(v => v.Detalles)! // Incluir los detalles en la consulta
            .ThenInclude(d => d.Producto)
            .FirstOrDefaultAsync(v => v.Id == id);

        if (venta == null) return NotFound();

        return venta;
    }
}