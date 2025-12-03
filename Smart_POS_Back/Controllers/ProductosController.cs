using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Smart_POS_Back.Data;
using Smart_POS_Back.Models;

namespace Smart_POS_Back.Controllers;

[Route("api/[controller]")]
[ApiController]
public class ProductosController : ControllerBase
{
    private readonly AppDbContext _context;

    public ProductosController(AppDbContext context)
    {
        _context = context;
    }

    // GET: api/productos
    // Retorna todos los productos en formato JSON
    [HttpGet]
    public async Task<ActionResult<IEnumerable<Producto>>> GetProductos()
    {
        return await _context.Productos.ToListAsync();
    }

    // GET: api/productos/buscar/{codigo}
    // Busca un producto específico por código de barras
    [HttpGet("buscar/{codigo}")]
    public async Task<ActionResult<Producto>> GetProductoPorCodigo(string codigo)
    {
        var producto = await _context.Productos
            .FirstOrDefaultAsync(p => p.CodigoBarras == codigo);

        if (producto == null)
        {
            return NotFound("Producto no encontrado");
        }

        return producto;
    }

    // POST: api/productos
    // Crea un nuevo producto en la base de datos
    [HttpPost]
    public async Task<ActionResult<Producto>> PostProducto(Producto producto)
    {
        _context.Productos.Add(producto);
        await _context.SaveChangesAsync();

        return CreatedAtAction(nameof(GetProductos), new { id = producto.Id }, producto);
    }
}