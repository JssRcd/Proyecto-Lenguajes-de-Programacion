using System.Net;
using System.Net.Sockets;
using System.Text;

namespace Smart_POS_Back.Services;

public class SocketServerService : BackgroundService
{
    private TcpListener? _listener; // Puede ser nulo al inicio
    private readonly int _port = 8888;
    
    // Objeto para sincronización (Lock)
    private static readonly object _lockLog = new object();

    // -----------------------------------------------------------------------
    // CORRECCIÓN: Constructor VACÍO (o bórralo).
    // NO pongas 'TcpListener listener' en los paréntesis.
    // -----------------------------------------------------------------------
    public SocketServerService()
    {
        // No necesitamos nada aquí por ahora.
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        try
        {
            // Creamos el Listener AQUÍ manualmente, no en el constructor
            _listener = new TcpListener(IPAddress.Any, _port);
            _listener.Start();
            
            Console.WriteLine($"[Socket Server] Iniciado en puerto {_port}");

            while (!stoppingToken.IsCancellationRequested)
            {
                // Aceptamos cliente
                var client = await _listener.AcceptTcpClientAsync(stoppingToken);
                
                // Lanzamos hilo
                Thread clientThread = new Thread(HandleClient);
                clientThread.IsBackground = true;
                clientThread.Start(client);
            }
        }
        catch (OperationCanceledException)
        {
            // Apagado normal
        }
        catch (Exception ex)
        {
            Console.WriteLine($"[Socket Error] {ex.Message}");
        }
        finally
        {
            _listener?.Stop();
        }
    }

    private void HandleClient(object? obj)
    {
        if (obj is not TcpClient client) return;

        NetworkStream stream = client.GetStream();
        byte[] buffer = new byte[1024];
        int bytesRead;
        int threadId = Thread.CurrentThread.ManagedThreadId;

        try
        {
            while ((bytesRead = stream.Read(buffer, 0, buffer.Length)) != 0)
            {
                string incoming = Encoding.UTF8.GetString(buffer, 0, bytesRead);
                
                lock (_lockLog)
                {
                    Console.ForegroundColor = ConsoleColor.Cyan;
                    Console.WriteLine($"[Hilo {threadId}] Recibido: {incoming}");
                    Console.ResetColor();
                }

                // Echo de prueba
                byte[] response = Encoding.UTF8.GetBytes("Recibido OK");
                stream.Write(response, 0, response.Length);
            }
        }
        catch
        {
            // Cliente desconectado abruptamente
        }
        finally
        {
            client.Close();
        }
    }
}